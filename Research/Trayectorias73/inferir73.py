"""Inferencia ciega. Las entradas se codifican de a una, sin gemelos, etiquetas ni identificadores."""

import json
import sys
import time

import numpy as np
import torch
from capas66 import sha

from banco73 import HERE, ROOT
from red73 import Net


def load(indexes=None):
    result = []
    for card in json.loads((HERE / "Entrenamiento.json").read_text()):
        i = card["index"]
        if indexes is not None and i not in indexes:
            continue
        p = HERE / "pesos" / f"color{i}.npz"
        assert sha(p) == card["sha256"] and sha(HERE / "red73.py") == card["model"]
        m = Net(i)
        with np.load(p, allow_pickle=False) as f:
            m.load_state_dict(
                {k: torch.from_numpy(a) for k, a in f.items()}, strict=True
            )
        assert sum(a.numel() for a in m.parameters()) == card["parameters"]
        assert all(torch.isfinite(a).all() for a in m.parameters())
        result.append(m.eval())
    if not result:
        raise ValueError("Ninguna red cargada")
    return result


def challenge(x):
    # Pruebas de sensibilidad de la medida. El centro y la corona pueden recibir distinta iluminación.
    a = x.astype("f")
    u = np.clip((np.arange(38) * 0.25 + 0.5 - 5.6) / 3.55, 0, 1)
    ramp = (u * u * (3 - 2 * u))[None, :, None, None]
    initial = np.median((a[:, :5, :, :3] - a[:, :5, :, 6:9]).mean(1), 1).clip(-24, 24)[
        :, None, None, :
    ]
    delta = (
        ramp
        * initial
        * np.r_[np.full(5, 0.075), np.full(8, 0.045)][None, None, :, None]
    )
    drift = a.copy()
    for k in (0, 9):
        drift[..., k : k + 3] += delta
    # Recalcular las diferencias cromáticas locales preservando la referencia de falange.
    r = a[..., 12:15] + 14
    offset = 240 * np.log((drift[..., :3] + r).clip(1) / (a[..., :3] + r).clip(1))
    drift[..., 18:20] += offset[..., 1:] - offset[..., :1]
    return drift


@torch.inference_mode()
def predict(nets, x, stress=True):
    x = np.asarray(x)
    if x.ndim != 4 or x.shape[1:] != (38, 13, 24) or not np.isfinite(x).all():
        raise ValueError("Registro no interpretable")
    data = torch.from_numpy(np.ascontiguousarray(x)).float()
    if stress:
        data = torch.cat([data, torch.from_numpy(challenge(x))], 0)
    pred = torch.stack([m(data)[0] for m in nets], 1).cpu().numpy()
    if not np.isfinite(pred).all():
        raise ValueError("Predicción no finita")
    return np.stack(np.split(pred, 2 if stress else 1), 1)


def path(group, name):
    return ROOT / ("pronosticos-" + group + "-" + name + ".npz")


def run(group, nets):
    from politica73 import check

    from preparar73 import BANKS, source

    if group not in ("desarrollo", "control"):
        check()
    for name in BANKS[group][1]:
        target = path(group, name)
        if target.exists():
            continue
        src = source(group, name)
        tic = time.monotonic()
        with np.load(src, allow_pickle=False) as f:
            keys, x = f["keys"], f["x"]
        out = (
            np.concatenate(
                [predict(nets, x[j : j + 40]) for j in range(0, len(keys), 40)]
            )
            if len(keys)
            else np.empty((0, 2, len(nets), 9), "f")
        )
        np.savez(
            target,
            keys=keys,
            values=out,
            source=sha(src),
            model=sha(HERE / "Entrenamiento.json"),
        )
        print(group, name, len(out), round(time.monotonic() - tic, 2), flush=True)


if __name__ == "__main__":
    torch.set_num_threads(3)
    models = load()
    for g in sys.argv[1:]:
        run(g, models)
