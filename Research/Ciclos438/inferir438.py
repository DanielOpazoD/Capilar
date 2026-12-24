"""Calibración por banco del acierto conjunto. Inferencia en una sola toma."""

import json
from functools import lru_cache

import numpy as np
import torch

from datos438 import HERE, SELECT, Z6, Z7, features
from train438 import Model

ARMS = ("tabular", "temporal", "hipotesis", "pares", "conjunto")
PROB = ("cross", "short", "long", "stall", "priorOK", "altOK", "harm", "gain", "late")
FILE = HERE / "Calibracion438.json"


@lru_cache
def net(i):
    model = Model(i // 4)
    with np.load(HERE / f"nube/pesos/color{i}.npz", allow_pickle=False) as f:
        model.load_state_dict({k: torch.from_numpy(v) for k, v in f.items()})
    return model.eval()


@torch.inference_mode()
@torch.backends.nnpack.flags(enabled=False)
def raw(x, fold=None):
    if x.shape[1:] != (38, 146) or not np.isfinite(x).all():
        raise ValueError("Se requieren perfiles finitos de 38 por 146")
    if fold is not None and fold not in range(4):
        raise ValueError("Banco desconocido")
    models = [net(i) for i in range(16) if fold is None or i % 4 == fold]
    out = []
    for block in torch.from_numpy(x).split(192):
        out.append(np.stack([model(block).numpy() for model in models]))
    a = np.concatenate(out, axis=1).astype(float)
    if not np.isfinite(a).all():
        raise ValueError("Salidas no finitas")
    arms = a.reshape(4, -1, len(x), 17).mean(1)
    combined = a.mean(0, keepdims=True)
    combined[:, :, 11:] = arms[2:, :, 11:].mean(0)
    arms[:2, :, 11:] = 0
    return np.concatenate([arms, combined])


def sigmoid(x):
    return 1 / (1 + np.exp(-np.clip(x, -35, 35)))


def calibrate(logits, y, valid):
    # Escala positiva por cabeza. El cruce tardío solo se entrena en recuperaciones.
    params = []
    for j in range(len(PROB)):
        mask = valid if j != 8 else valid & (y[:, 0] > 0)
        if j in (6, 7):
            mask = valid & (y[:, 1] > 0)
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
                "margin": float(row[11:14].mean()),
                "last": float(row[13]),
                "separation": float(row[14:].mean()),
            }
    return out


@lru_cache
def load():
    return json.loads(FILE.read_text())["params"]


def predict(x, previous, old, h):
    return summarize(raw(features(x, previous, old, h)), load())


def historical():
    from train438 import targets
    from verificar438 import verify

    verify()
    torch.set_num_threads(1)
    screen = np.load(Z6 / "screen.npy", mmap_mode="r")
    rows = list(map(json.loads, (Z6 / "dev.jsonl").open()))
    h = list(map(json.loads, (Z6 / "reloj435.jsonl").open()))
    x = features(screen, [r[11] for r in rows], [r[4]["final"] for r in rows], h)
    labels = torch.zeros((len(rows), 9))
    labels[:, 1] = torch.tensor([float(r[0] or 0) for r in rows])
    import csv

    stall = []
    for n in (400, 406, 412, 418, 424, 430):
        with (HERE.parent / f"Ciclos{n - 4}" / f"Evaluacion{n}.csv").open() as f:
            for r in csv.DictReader(f):
                assert abs(float(r["T"] or 0) - float(rows[len(stall)][0] or 0)) < 1e-5
                stall.append(int(r["case"] == "detenida"))
    labels[:, 2] = torch.tensor(stall)
    y = targets(torch.from_numpy(x), labels).numpy().astype(float)
    bank = np.arange(len(rows)) // 960
    allowed = np.isin(bank, SELECT) & np.array([bool(r[1]["valid"]) for r in rows])
    a = np.empty((5, len(rows), 17))
    for b in range(6):
        a[:, bank == b] = raw(x[bank == b], SELECT.index(b) if b in SELECT else None)

    def params(mask):
        return {k: calibrate(v, y, mask) for k, v in zip(ARMS, a, strict=True)}

    FILE.write_text(
        json.dumps(
            {"params": params(allowed), "n": int(allowed.sum())},
            indent=1,
            allow_nan=False,
        )
        + "\n"
    )
    with (Z7 / "gpu.jsonl").open("w") as f:
        for b in range(6):
            for v in summarize(a[:, bank == b], params(allowed & (bank != b))):
                f.write(json.dumps(v, allow_nan=False) + "\n")


if __name__ == "__main__":
    historical()
