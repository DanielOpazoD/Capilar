"""Leer cada toma independientemente. Agregar 16 redes de cuatro ramas."""

import json
import sys
from functools import lru_cache
from hashlib import sha256

import numpy as np

from lotes564 import HERE, WORK

NAMED = [
    "evento",
    "cruce",
    "tiempo",
    "nivel",
    "confirmado",
    "error",
    "velocidad",
    "restante",
    "deriva",
    "pausa",
    "esperanza",
    "sd",
    "mediana",
    "concentracion",
]


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


@lru_cache(None)
def model(index):
    import torch

    from train566 import Model

    path = HERE / f"nube/pesos/color{index}.npz"
    report = json.loads(path.with_suffix(".json").read_text())
    assert (report["arm"], report["fold"]) == divmod(index, 4)
    assert report["index"] == index and digest(path) == report["sha256"]
    assert (
        report["input"]
        == json.loads((HERE / "nube/matrices.json").read_text())["input"]
    )
    assert report["model"] == digest(HERE / "train566.py")
    net = Model()
    with np.load(path, allow_pickle=False) as data:
        net.load_state_dict({k: torch.from_numpy(data[k]) for k in data.files})
    return net.eval()


def infer(x):
    import torch

    from train566 import features, times

    torch.set_num_threads(1)
    data = torch.tensor(x, dtype=torch.float32)
    out = []
    with torch.inference_mode():
        grid = times("cpu")
        for arm in range(4):
            inputs = features(data, arm)
            for k in range(4):
                net = model(arm * 4 + k)
                p = torch.cat([net(v) for v in inputs.split(96)])
                density = p[:, :, 10:].softmax(-1)
                avg = (density * grid).sum(-1)
                sd = ((density * (grid - avg.unsqueeze(-1)) ** 2).sum(-1)).sqrt()
                cum = density.cumsum(-1)
                med = grid[(cum >= 0.50).int().argmax(-1)]
                conf = (density * (abs(grid - avg.unsqueeze(-1)) < 0.5)).sum(-1)
                p[:, :, [0, 1, 3, 4, 9]] = p[:, :, [0, 1, 3, 4, 9]].sigmoid()
                p[:, :, 2] += 5
                p[:, :, 5] = torch.nn.functional.softplus(p[:, :, 5])
                p[:, :, 6:8] /= 20
                extra = torch.stack([avg, sd, med, conf], 2)
                out.append(torch.cat([p[:, :, :10], extra], 2).numpy())
    return np.stack(out, axis=2)


def summarize(p, x):
    # Para la latencia se leen los mismos pesos causales en cada instante,
    # sin que una decisión tardía elija a posteriori un corte temprano.
    last = (x[:, :, 59] > 0.5).sum(1) - 1
    assert min(last) >= 12 and np.isfinite(p).all()
    idx = np.arange(len(x))
    output = {}
    group = np.stack(
        [np.median(p[:, :, i : i + 4], axis=2) for i in range(0, 16, 4)], 2
    )
    pooled = np.median(p[:, :, 4:], 2)
    final = pooled[idx, last]
    for j, k in enumerate(NAMED):
        output[k] = final[:, j]
        output[k + "SD"] = np.std(p[idx, last, 4:, j], axis=-1)
        for arm in range(4):
            output[f"{k}{arm}"] = group[idx, last, arm, j]
    for lag in (1, 2, 4, 6, 10):
        v = pooled[idx, last - lag]
        for j in [1, 2, 3, 4, 6, 7, 9, 10]:
            output[f"{NAMED[j]}D{lag}"] = final[:, j] - v[:, j]
    output["ultimo"] = last
    for j in (1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 13):
        output["serie" + NAMED[j]] = np.where(
            x[:, :, 59] > 0.5, pooled[:, :, j], np.nan
        )
    return output


def predict(x):
    return summarize(infer(x), x)


def run(name):
    with np.load(WORK / f"{name}.npz", allow_pickle=False) as src:
        x = src["x"]
    y = predict(x)
    np.savez_compressed(WORK / f"red-{name}.npz", **y)
    print(name, len(x), flush=True)


if __name__ == "__main__":
    for name in sys.argv[1:]:
        run(name)
