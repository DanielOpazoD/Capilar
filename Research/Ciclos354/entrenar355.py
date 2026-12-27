"""Comparación emparejada. Los dos brazos difieren solo en la pérdida por intervención."""

import json
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np
import torch
from red345 import store
from tejido343 import GRID, realign
from torch.nn import functional as F

from banco354 import HERE, B
from luz355 import representation, settings
from preparar355 import read
from red355 import ARMS, SEEDS, Net


def batch(tag):
    assert tag in ("ajuste", "previo", "cal", "prevcal")
    rr, z = read(tag)
    k = 16 if tag in ("ajuste", "cal") else 7
    ok = z["valid"]
    if tag in ("ajuste", "previo"):
        counts = Counter(r["sha"] for r in rr)
        ok &= np.array([counts[r["sha"]] == 1 for r in rr])
    truth = np.array([r["T"] or -1 for r in rr])
    null = np.array([r["case"] == "nula" for r in rr])
    y = np.array(
        [
            realign(r["latent"], s - r["start"])
            for r, s in zip(rr, z["start"], strict=True)
        ]
    )
    return {
        "x": representation(z, settings()),
        "valid": ok,
        "t": truth.astype("f"),
        "shape": (np.log1p(15 * y.clip(0, 1)) / np.log(16)).astype("f"),
        "null": null,
        "match": np.array([r.get("match", 0) for r in rr], dtype=np.int64),
        "groups": np.arange(len(rr)).reshape(-1, k),
    }


def avg(y, v):
    return (y * v).sum() / v.sum().clamp(min=1)


def huber(y, x, beta=0.25):
    return F.smooth_l1_loss(y, x, reduction="none", beta=beta)


def alignment(p, z):
    # Las cuatro exposiciones ven un mismo tejido. La segunda intervención cambia su duración.
    v = z["valid"].view(-1, 4, 4)
    t = p["t"].view(-1, 4, 4)
    score = p["event"].view(-1, 4, 4)
    target = z["t"].view(-1, 4, 4)
    mask = v[:, :, :1] & v[:, :, 1:]
    delta = t[:, :, 1:] - t[:, :, :1]
    light = avg(huber(delta[:, :2], torch.zeros_like(delta[:, :2])), mask[:, :2])
    ev = avg(abs(score[:, :, 1:] - score[:, :, :1]), mask)
    response = avg(
        huber(t[:, 1] - t[:, 0], target[:, 1] - target[:, 0]), v[:, 1] & v[:, 0]
    )
    idx = torch.arange(len(v))
    mate = z["match"].view(-1, 16)[:, 0]
    rank = avg(F.softplus(score[:, 2] - score[idx, mate]), v[:, 2] & v[idx, mate])
    return 0.55 * light + 0.12 * ev + 0.32 * response + 0.5 * rank


def loss(p, z):
    t = z["t"]
    v = z["valid"]
    a = v & (t > 0)
    # La clase de duración solo se aprende cuando hubo recuperación.
    late = t >= 8
    grid = torch.tensor(GRID, dtype=t.dtype)
    cdf = F.binary_cross_entropy_with_logits(
        p["after"], torch.sigmoid((t[:, None] - grid) / 0.14), reduction="none"
    ).mean(1)
    temporal = avg((huber(p["t"], t) + cdf) * (1 + 0.28 * (t >= 6)), a)
    trace = avg(huber(p["d"], z["shape"], 0.10).mean(1), v)
    event = (
        0.48 * avg(F.softplus(-p["event"]), a)
        + 0.48 * avg(F.softplus(p["event"]), v & ~a & ~z["null"])
        + 0.14 * avg(F.softplus(p["event"]), v & z["null"])
    )
    duration = 0.36 * avg(F.softplus(-p["late"]), late & a) + 0.64 * avg(
        F.softplus(p["late"]), ~late & a
    )
    return temporal + 1.5 * trace + 0.91 * event + 0.38 * duration


def train(job):
    arm, seed = job
    torch.set_num_threads(1)
    torch.manual_seed(seed)
    torch.use_deterministic_algorithms(True)

    def dataset(tag):
        with np.load(B / ("fit_" + tag + ".npz"), allow_pickle=False) as f:
            return {k: torch.from_numpy(f[k]) for k in f.files}

    train = [dataset(k) for k in ["previo", "ajuste"]]
    cal = [dataset(k) for k in ["prevcal", "cal"]]
    net = Net()
    net.normalize(torch.cat([d["x"][d["valid"]] for d in train]))
    optim = torch.optim.AdamW(net.parameters(), lr=0.0028, weight_decay=0.012)
    epochs = 40
    schedule = torch.optim.lr_scheduler.CosineAnnealingLR(
        optim, epochs, eta_min=0.00018
    )
    best = float("inf")
    log = []
    for epoch in range(1, epochs + 1):
        net.train()
        for j, d in enumerate(train):
            g = d["groups"]
            for ids in torch.randperm(len(g)).split(16 if j == 0 else 8):
                ix = g[ids].flatten()
                z = {k: v[ix] for k, v in d.items() if k != "groups"}
                optim.zero_grad(set_to_none=True)
                p = net(z["x"])
                cost = loss(p, z)
                if j == 1 and arm == "conjunta":
                    cost = cost + alignment(p, z)
                cost.backward()
                torch.nn.utils.clip_grad_norm_(
                    net.parameters(), 1.0, error_if_nonfinite=True
                )
                optim.step()
        schedule.step()
        if epoch % 4 == 0:
            net.eval()
            with torch.inference_mode():
                scores = []
                for j, z in enumerate(cal):
                    p = net(z["x"])
                    scores.append(
                        float(loss(p, z) + (0.55 * alignment(p, z) if j else 0))
                    )
                metric = 0.5 * sum(scores)
                log.append([epoch, *scores])
                if metric < best:
                    best = metric
                    chosen = epoch
                    store(HERE / f"pesos/{arm}{seed}.npz", net)
    return {"arm": arm, "seed": seed, "epoch": chosen, "history": log}


if __name__ == "__main__":
    (HERE / "pesos").mkdir(exist_ok=True)
    for tag in ("previo", "ajuste", "prevcal", "cal"):
        data = batch(tag)
        np.savez(B / ("fit_" + tag + ".npz"), **data)
        print(tag, data["x"].shape, int(data["valid"].sum()), flush=True)
    out = []
    with ProcessPoolExecutor(3) as pool:
        for f in as_completed(
            [pool.submit(train, (a, s)) for a in ARMS for s in SEEDS]
        ):
            row = f.result()
            out.append(row)
            print(row["arm"], row["seed"], row["epoch"], flush=True)
    (HERE / "Entrenamiento355.json").write_text(
        json.dumps(sorted(out, key=lambda x: (x["arm"], x["seed"])), indent=2) + "\n"
    )
