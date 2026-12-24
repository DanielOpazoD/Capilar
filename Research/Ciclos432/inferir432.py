"""Calibración por banco del acierto conjunto. Inferencia en una sola toma."""

import json
from functools import lru_cache

import numpy as np
import torch

from datos432 import HERE, SELECT, Z6, features
from train432 import Model

ARMS = ("tabular", "temporal", "regional", "pareado", "conjunto")
PROB = (
    "cross",
    "prolonged",
    "joint",
    "beforeOK",
    "anchorOK",
    "mixOK",
    "hidden",
    "stall",
    "late",
)
FILE = HERE / "Calibracion432.json"


@lru_cache
def net(i):
    model = Model(i // 4)
    with np.load(HERE / f"nube/pesos/color{i}.npz", allow_pickle=False) as f:
        model.load_state_dict({k: torch.from_numpy(v) for k, v in f.items()})
    return model.eval()


@torch.inference_mode()
@torch.backends.nnpack.flags(enabled=False)
def raw(x, fold=None):
    if x.shape[1:] != (38, 144) or not np.isfinite(x).all():
        raise ValueError("Se requieren perfiles finitos de 38 por 144")
    if fold is not None and fold not in range(4):
        raise ValueError("Banco desconocido")
    models = [net(i) for i in range(16) if fold is None or i % 4 == fold]
    out = []
    for block in torch.from_numpy(x).split(192):
        out.append(np.stack([model(block).numpy() for model in models]))
    a = np.concatenate(out, axis=1).astype(float)
    if not np.isfinite(a).all():
        raise ValueError("Salidas no finitas")
    arms = a.reshape(4, -1, len(x), 11).mean(1)
    return np.concatenate([arms, a.mean(0, keepdims=True)])


def sigmoid(x):
    return 1 / (1 + np.exp(-np.clip(x, -35, 35)))


def calibrate(logits, y, valid):
    # Escala positiva por cabeza. El cruce tardío solo se entrena en recuperaciones.
    params = []
    for j in range(len(PROB)):
        mask = valid if j != 8 else valid & (y[:, 0] > 0)
        gold = y[mask, j]
        z = logits[mask, j]
        mat = np.stack((np.ones(len(z)), z), 1)
        beta = np.array([0.0, 1.0])
        for _ in range(20):
            p = sigmoid(mat @ beta)
            h = (mat.T * (p * (1 - p))) @ mat + np.diag([4.0, 10.0])
            g = mat.T @ (p - gold) + [4 * beta[0], 10 * (beta[1] - 1)]
            beta -= np.linalg.solve(h, g).clip(-0.5, 0.5)
            beta[1] = np.clip(beta[1], 0.1, 3)
        params.append(beta.tolist())
    return params


def summarize(a, params):
    out = [{} for _ in range(a.shape[1])]
    for key, w in zip(ARMS, a, strict=True):
        bias, scale = np.array(params[key]).T
        prob = sigmoid(bias + w[:, :9] * scale)
        for d, row, p in zip(out, w, prob, strict=True):
            d[key] = {
                **dict(zip(PROB, p.tolist(), strict=True)),
                "shortTime": float(7 + row[9]),
                "time": float(7 + row[10]),
            }
    return out


@lru_cache
def load():
    return json.loads(FILE.read_text())["params"]


def predict(x, prev):
    return summarize(raw(features(x, prev)), load())


def development():
    from verificar432 import verify

    verify()
    torch.set_num_threads(1)
    x = np.load(Z6 / "screen.npy", mmap_mode="r")
    prev = list(map(json.loads, (Z6 / "red.jsonl").open()))
    z = features(x, prev)
    y = []
    for n in (400, 406, 412, 418, 424, 430):
        import csv

        root = HERE.parent / f"Ciclos{n - 4}"
        pairs = json.loads((root / f"Pixeles{n}b.json").read_text())["pairs"]
        lost = {p[k]: p["sameThroughT90"] for p in pairs for k in ("key", "control")}
        with (root / f"Evaluacion{n}.csv").open() as f:
            for r in csv.DictReader(f):
                t = float(r["T"] or 0)
                clocks = list(z[len(y), 0, 124:127].astype(float))
                clocks.append(sum(clocks[:2]) * 0.5)
                y.append(
                    [
                        t > 0,
                        t >= 8,
                        *[0 < t < 8 and 0 < u < 8 and abs(t - u) < 0.5 for u in clocks],
                        lost.get(r["key"], False),
                        r["case"] == "detenida",
                        t >= 8,
                        int(r["valid"]),
                    ]
                )
    y = np.asarray(y, dtype=float)
    assert y.shape == (5760, 10)
    bank = np.arange(len(y)) // 960
    a = np.empty((5, len(y), 11))
    for b in range(6):
        sel = bank == b
        a[:, sel] = raw(z[sel], SELECT.index(b) if b in SELECT else None)
    allowed = np.isin(bank, SELECT) & (y[:, -1] == 1)

    def parameters(mask):
        return {k: calibrate(v, y, mask) for k, v in zip(ARMS, a, strict=True)}

    params = parameters(allowed)
    FILE.write_text(
        json.dumps(
            {"params": params, "n": int(allowed.sum())}, indent=2, allow_nan=False
        )
        + "\n"
    )
    with (Z6 / "gpu.jsonl").open("w") as dst:
        for b in range(6):
            for r in summarize(a[:, bank == b], parameters(allowed & (bank != b))):
                dst.write(json.dumps(r, allow_nan=False) + "\n")


if __name__ == "__main__":
    development()
