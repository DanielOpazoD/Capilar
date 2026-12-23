"""Comparación con igual arquitectura e inicialización, cambiando solo la pérdida pareada."""

import json
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import torch
import torch.nn.functional as F
from tejido343 import realign

from banco366 import HERE, B
from etapas367 import pairs
from perfiles366 import get
from red367 import ARMS, DIR, SEEDS, Net, input_data


def prepare():
    torch.set_num_threads(1)
    xx = []
    vv = []
    truth = []
    pair = []
    valid = []
    for name in [
        "Examen",
        "Replica",
        "Control",
        "Transferencia",
        "oldFactor",
        "oldEstres",
    ]:
        rr, z = get(name)
        if name == "oldEstres":
            keep = np.array([(r["seed"] - 28504001) % 50 < 30 for r in rr])
            rr = [r for r, k in zip(rr, keep, strict=True) if k]
            z = {k: v[keep] for k, v in z.items()}
        x, v = input_data(z)
        xx.append(x)
        vv.append(v)
        offset = len(truth)
        pair.extend([(a + offset, b + offset) for a, b in pairs(rr)])
        for r, start, ok in zip(rr, z["start"], z["valid"], strict=True):
            truth.append(
                {
                    "seed": r["seed"],
                    "digest": r["sha"],
                    "t": r["T"] or 0,
                    "stop": r["case"] == "detenida",
                    "y": realign(r["latent"], start - r["start"]),
                }
            )
            valid.append(bool(ok))
    dup = Counter(t["digest"] for t in truth)
    mask = np.array(
        [good and dup[r["digest"]] == 1 for r, good in zip(truth, valid, strict=True)]
    )
    pair = np.array([(i, j) for i, j in pair if mask[i] and mask[j]])
    assert len(truth) == 2164 and all(
        truth[i]["seed"] == truth[j]["seed"] and truth[i]["t"] and truth[j]["stop"]
        for i, j in pair
    )
    np.savez(
        B / "aprendizaje.npz",
        x=np.concatenate(xx),
        v=np.concatenate(vv),
        pair=pair,
        mask=mask,
        seed=[r["seed"] for r in truth],
        t=np.array([r["t"] for r in truth], "f"),
        stop=[r["stop"] for r in truth],
        y=np.array([r["y"] for r in truth], "f"),
    )
    return {
        "total": len(truth),
        "used": int(mask.sum()),
        "pairs": len(pair),
        "hands": len({t["seed"] for t in truth}),
    }


def loss(net, p, t, y, stop, pair, paired):
    yes = t > 0
    event = p["event"]
    w = 1 + 0.65 * stop.float()
    binary = (F.softplus(torch.where(yes, -event, event)) * w).mean()
    # El error de nivel se conserva en ambos brazos. La etiqueta nula no es una curva de recarga.
    e = p["d"] - y
    element = F.smooth_l1_loss(e, torch.zeros_like(e), beta=0.035, reduction="none")
    trace = element[yes | stop]
    absolute = 0.4 * trace.mean() + 0.6 * trace[:, 26:].mean()
    target = (-0.5 * ((net.bins[None] - t[yes, None]) / 0.29) ** 2).softmax(1)
    cross = -(target * p["logits"][yes].log_softmax(1)).sum(1)
    clock = F.smooth_l1_loss(p["t"][yes], t[yes], beta=0.34) + 0.23 * cross.mean()
    late = F.binary_cross_entropy_with_logits(p["late"][yes], (t[yes] >= 8).float())
    objective = 17 * absolute + 0.54 * binary + 0.60 * clock + 0.18 * late
    if paired and len(pair):
        i, j = pair.T
        # Mismo peso a cada par, incluso si el signo medido es erróneo.
        gap = e[j, 26:] - e[i, 26:]
        difference = F.smooth_l1_loss(gap, torch.zeros_like(gap), beta=0.022)
        final = gap[:, -3:].mean(1)
        tail = F.smooth_l1_loss(final, torch.zeros_like(final), beta=0.018)
        objective = (
            objective
            + 20 * difference
            + 20 * tail
            + 0.2 * F.softplus(event[j] - event[i]).mean()
        )
    return objective


def train(work):
    seed, arm = work
    torch.set_num_threads(1)
    torch.manual_seed(seed)
    torch.use_deterministic_algorithms(True)
    rng = np.random.default_rng(seed)
    shuffle = np.random.default_rng([seed, 368])
    with np.load(B / "aprendizaje.npz", allow_pickle=False) as a:
        valid = a["mask"]
        hands = a["seed"]
        pair = a["pair"]
        x, v, t, y, stop = [
            torch.from_numpy(a[k]) for k in ("x", "v", "t", "y", "stop")
        ]
    net = Net()
    net.setup(x[valid], v[valid])
    optim = torch.optim.AdamW(net.parameters(), lr=0.004, weight_decay=0.01)
    epochs = 34
    schedule = torch.optim.lr_scheduler.CosineAnnealingLR(
        optim, epochs, eta_min=0.00025
    )
    log = []
    groups = defaultdict(list)
    for idx in np.where(valid)[0]:
        groups[hands[idx]].append(idx)
    for epoch in range(epochs):
        order = rng.permutation(sorted(groups))
        values = []
        for batch in np.array_split(order, 12):
            ix = np.array([j for k in batch for j in groups[k]])
            back = np.full(len(valid), -1, int)
            back[ix] = np.arange(len(ix))
            mates = back[pair]
            mates = torch.from_numpy(mates[(mates >= 0).all(1)])
            if arm == "barajado" and len(mates) > 1:
                # Control negativo. Romper la correspondencia entre manos dentro del lote.
                order_pair = shuffle.permutation(len(mates))
                mates[order_pair, 1] = mates[np.roll(order_pair, 1), 1].clone()
            optim.zero_grad(set_to_none=True)
            out = net(x[ix], v[ix])
            cost = loss(net, out, t[ix], y[ix], stop[ix], mates, arm != "simple")
            cost.backward()
            torch.nn.utils.clip_grad_norm_(
                net.parameters(), 2.0, error_if_nonfinite=True
            )
            optim.step()
            values.append(cost.item())
        schedule.step()
        log.append(float(np.mean(values)))
        if epoch % 8 == 0:
            print(arm, seed, epoch, round(log[-1], 4), flush=True)
    np.savez_compressed(
        DIR / f"{arm}{seed}.npz", **{k: p.numpy() for k, p in net.state_dict().items()}
    )
    return {"seed": seed, "arm": arm, "loss": log}


if __name__ == "__main__":
    DIR.mkdir(exist_ok=True)
    extra = "--control" in sys.argv
    data = {"control": "barajado"} if extra else prepare()
    arms = ("barajado",) if extra else ARMS
    print(data, flush=True)
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 2) as pool:
        data["training"] = list(
            pool.map(train, [(seed, arm) for seed in SEEDS for arm in arms])
        )
    (HERE / ("Barajado368.json" if extra else "Entrenamiento367.json")).write_text(
        json.dumps(data, indent=2, allow_nan=False) + "\n"
    )
