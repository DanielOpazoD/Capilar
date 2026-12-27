"""Red retrospectiva temporal y espacial con supervisión separada de las causas de error."""

import json
import os
import sys
import time
from functools import lru_cache

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

from datos602 import HERE, WORK
from extraer602 import paths

DEVICE = os.environ.get("CAPILAR_604", "cpu")
torch.set_num_threads(3)
FOLDS = 3
CLASS = {
    "llega": 0,
    "detenida": 1,
    "mixta": 2,
    "sombra": 3,
    "reflejo": 4,
    "giro": 4,
    "extendida": 4,
    "pendiente": 5,
    "copia": 3,
}


def inputs(name):
    streams = []
    curves = []
    refs = []
    for path in paths(name):
        n = path.stem[3:]
        streams.append(np.load(path.with_name("signal" + n + ".npy")))
        curves.append(np.load(path.with_name("curve" + n + ".npy")))
        with np.load(path.with_name("ref" + n + ".npz")) as a:
            refs.append(dict(a))
    ref = {k: np.concatenate([a[k] for a in refs]) for k in refs[0]}
    return np.concatenate(streams), np.concatenate(curves), ref


def rows(name):
    return json.loads((WORK / (name + ".json")).read_text())


def series(x, c, arm, q):
    use = x[:, :, :32] if arm == 0 else x[:, :, 32:] if arm == 1 else x
    w = use[:, 1:].reshape(len(x), 20, 5, -1)
    pool = np.concatenate((use[:, :1], w.mean(2)), 1)
    if arm >= 2:
        pool = np.concatenate((pool, c), 2)
    if arm == 3:
        from fase604 import phase

        phases = np.concatenate(
            [phase(x[j : j + 1024], q[j : j + 1024, 8]) for j in range(0, len(x), 1024)]
        )
        pool = np.concatenate([pool, phases], 2)
    delta = np.diff(pool, axis=1, prepend=pool[:, :1])
    return np.concatenate([pool, delta], 2)


class Risk(nn.Module):
    def __init__(self, k, m):
        super().__init__()
        self.encode = nn.Sequential(
            nn.Linear(k, 96), nn.SiLU(), nn.Linear(96, 64), nn.SiLU()
        )
        # Dos vías. Una aprende formas temporales de cada rasgo. La otra retiene las ventanas locales.
        self.evolve = nn.Sequential(
            nn.Linear(21, 16), nn.SiLU(), nn.Linear(16, 6), nn.SiLU()
        )
        self.local = nn.Sequential(nn.Linear(64, 12), nn.SiLU())
        self.measure = nn.Sequential(nn.Linear(m, 48), nn.SiLU())
        self.head = nn.Sequential(
            nn.Linear(64 * 6 + 12 * 21 + 48, 128),
            nn.SiLU(),
            nn.Dropout(0.14),
            nn.Linear(128, 9),
        )

    def forward(self, x, q):
        a = self.encode(x)
        return self.head(
            torch.cat(
                (
                    self.evolve(a.transpose(1, 2)).flatten(1),
                    self.local(a).flatten(1),
                    self.measure(q),
                ),
                1,
            )
        )


def norm(v):
    axes = tuple(range(v.ndim - 1))
    return np.stack(
        [v.mean(axes, dtype=float), np.maximum(0.002, v.std(axes, dtype=float))]
    ).astype("f")


def transform(v, c):
    return np.arcsinh((v - c[0]) / c[1]).astype("f")


def training(name):
    if name not in ("aprende", "valida", "amplia"):
        raise ValueError("Partición reservada")
    x, c, r = inputs(name)
    meta = rows(name)
    # Concentrar el aprendizaje en las escenas de mayor confusión sin emplear su causa para filtrar.
    use = r["valid"] & ((r["f"][:, 4] > -6.0) | r["base"])
    y = np.array([[CLASS[row["caso"]], row["verdad"] or 0] for row in meta])
    err = y[:, 1] - r["net"]
    t = np.column_stack([y[:, 0], err.clip(-1.5, 1.5), abs(err) < 0.5])
    return x[use], c[use], r["f"][use], t[use].astype("f")


def objective(z, b):
    label = b[:, 0].long()
    yes = (label == 0).float()
    cls = F.cross_entropy(z[:, :6], label)
    # Éxito del reloj de referencia. La corrección se evalúa aparte.
    useful = F.binary_cross_entropy_with_logits(z[:, 6], yes * b[:, 2])
    delta = 0.55 * torch.tanh(z[:, 7])
    gap = delta - b[:, 1]
    clock = F.smooth_l1_loss(delta, b[:, 1], beta=0.12, reduction="none")
    risk = F.smooth_l1_loss(
        F.softplus(z[:, 8]), gap.abs().detach(), beta=0.14, reduction="none"
    )
    return (
        cls
        + 0.85 * useful
        + 1.8 * ((clock + 0.4 * risk) * yes).sum() / yes.sum().clamp_min(1.0)
    )


def tensors(*args):
    return [torch.tensor(a, device=DEVICE) for a in args]


def train(arm, fold, data, scale, steps):
    start = time.monotonic()
    x, q, y, xx, qq, yy = data
    torch.manual_seed(604111 + fold)
    net = Risk(x.size(2), q.size(1)).to(DEVICE)
    opt = torch.optim.AdamW(net.parameters(), lr=0.0022, weight_decay=0.022)
    best = np.inf
    epoch = 0
    for j in range(1, steps + 1):
        if j in (steps // 2, 3 * steps // 4):
            for g in opt.param_groups:
                g["lr"] *= 0.42
        ids = torch.randint(len(x), (192,), device=DEVICE)
        net.train()
        opt.zero_grad(set_to_none=True)
        loss = objective(net(x[ids], q[ids]), y[ids])
        loss.backward()
        nn.utils.clip_grad_norm_(net.parameters(), 1.0)
        opt.step()
        if j % 100 == 0:
            net.eval()
            with torch.no_grad():
                criterion = objective(net(xx, qq), yy).item()
            if criterion < best:
                best = criterion
                epoch = j
                weights = {
                    k: v.detach().cpu().numpy().copy()
                    for k, v in net.state_dict().items()
                }
    path = HERE / "pesos" / f"{arm}_{fold}.npz"
    np.savez(path, **weights, **scale)
    record = {
        "arm": arm,
        "fold": fold,
        "best": best,
        "selected": epoch,
        "steps": steps,
        "examples": len(x),
        "validation": len(xx),
        "batch": 192,
        "device": DEVICE,
    }
    path.with_suffix(".json").write_text(json.dumps(record, indent=2) + "\n")
    print(
        arm, fold, round(best, 5), epoch, round(time.monotonic() - start, 2), flush=True
    )


def fit(arms):
    (HERE / "pesos").mkdir(exist_ok=True)
    x, c, q, y = training("aprende")
    xx, cc, qq, yy = training("valida")
    print("Entrenamiento", len(x), len(xx), DEVICE, flush=True)
    if 3 in arms:
        assert arms == [3]
        x, c, q, y = [
            np.concatenate([a, b])
            for a, b in zip((x, c, q, y), training("amplia"), strict=True)
        ]
    for arm in arms:
        a = series(x, c, arm, q)
        scale = {"scaleX": norm(a), "scaleQ": norm(q)}
        data = tensors(
            transform(a, scale["scaleX"]),
            transform(q, scale["scaleQ"]),
            y,
            transform(series(xx, cc, arm, qq), scale["scaleX"]),
            transform(qq, scale["scaleQ"]),
            yy,
        )
        for i in range(FOLDS):
            train(arm, i, data, scale, 2600 if arm == 3 else 1800)
        del data, a


@lru_cache(None)
def load(arm, fold):
    with np.load(HERE / "pesos" / f"{arm}_{fold}.npz") as f:
        sx, sq = f["scaleX"], f["scaleQ"]
        model = Risk(sx.shape[1], sq.shape[1])
        model.load_state_dict(
            {k: torch.from_numpy(f[k]) for k in f if not k.startswith("scale")}
        )
    return model.eval().to(DEVICE), sx, sq


@torch.inference_mode()
def predict(x, c, q, arm):
    a = series(x, c, arm, q)
    _, sx, sq = load(arm, 0)
    aa, qq = tensors(transform(a, sx), transform(q, sq))
    votes = []
    for fold in range(FOLDS):
        model, xs, qs = load(arm, fold)
        assert np.array_equal(xs, sx) and np.array_equal(qs, sq)
        z = model(aa, qq)
        scores = torch.cat(
            [
                z[:, :6].softmax(1),
                z[:, 6:7].sigmoid(),
                0.55 * z[:, 7:8].tanh(),
                F.softplus(z[:, 8:9]),
            ],
            1,
        )
        votes.append(scores.cpu().numpy())
    return np.stack(votes, 1)


def cache(name):
    x, c, r = inputs(name)
    out = np.concatenate(
        [
            np.stack(
                [
                    predict(x[j : j + 512], c[j : j + 512], r["f"][j : j + 512], arm)
                    for arm in range(4)
                ],
                1,
            )
            for j in range(0, len(x), 512)
        ]
    )
    assert np.isfinite(out).all()
    np.save(WORK / (name + "_risk.npy"), out)
    np.savez(WORK / (name + "_ref.npz"), **r)
    print(name, out.shape, flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "train":
        fit([int(a) for a in sys.argv[2:]])
    elif sys.argv[1] == "cache":
        for name in sys.argv[2:]:
            cache(name)
