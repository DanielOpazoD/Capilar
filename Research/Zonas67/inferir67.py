"""Inferencia sobre imágenes. Las marcas de captura se usan únicamente en el lector."""

import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import torch

from red67 import Net, decoded

HERE = Path(__file__).resolve().parent
WEIGHTS = HERE / "pesos"
ROOT = HERE.parents[1] / "build/r67"
DEVICE = os.getenv("DEVICE67", "mps" if torch.backends.mps.is_available() else "cpu")


def load(k, device=DEVICE, folder=WEIGHTS):
    m = Net(k)
    with np.load(folder / f"zonas{k}.npz", allow_pickle=False) as a:
        m.load_state_dict({n: torch.from_numpy(v) for n, v in a.items()}, strict=True)
    return m.eval().to(device)


@torch.inference_mode()
def forward(net, arr):
    assert arr.ndim == 5 and arr.shape[2:] == (80, 48, 3) and arr.dtype == np.uint8
    x = torch.from_numpy(np.ascontiguousarray(arr)).to(next(net.parameters()).device)
    z, q = [v.cpu().numpy() for v in decoded(net(x))]
    if not (np.isfinite(z).all() and np.isfinite(q).all()):
        raise ValueError("Predicción no finita")
    return z, q


def run(nets, x):
    return tuple(np.stack(v, axis=1) for v in zip(*(forward(m, x) for m in nets)))


def fingerprint():
    from banco67 import sha

    return {
        p.name: sha(p)
        for p in [
            HERE / "red67.py",
            HERE / "inferir67.py",
            *[WEIGHTS / f"zonas{i}.npz" for i in range(3)],
        ]
    }


def ids_for(name):
    from banco67 import seeds

    if name == "puente":
        from puente67 import IDS

        return IDS
    return seeds(name)


def predict(name, models, cut=False):
    from banco67 import save

    path = ROOT / ("recorte" if cut else "pred")
    path.mkdir(exist_ok=True)
    ids = list(ids_for(name))
    start = time.monotonic()
    for i in ids:
        with np.load(ROOT / name / f"{i}.npz", allow_pickle=False) as a:
            x = a["rgb"]
            # Intervención solo para ensayos recortados. La red recibe únicamente la secuencia resultante.
            j = int(np.flatnonzero(a["g"][0, :, 1] >= -1.20)[0]) if cut else 0
        z, q = run(models, x[:1, j:] if cut else x)
        np.savez(path / f"{i}.npz", z=z, q=q, offset=j)
    save(path / (name + ".json"), fingerprint())
    print(name, cut, len(ids), DEVICE, round(time.monotonic() - start, 2), flush=True)


def recover(name, cut=False):

    path = ROOT / ("recorte" if cut else "pred")
    assert json.loads((path / (name + ".json")).read_text()) == fingerprint()
    for i in ids_for(name):
        with np.load(path / f"{i}.npz", allow_pickle=False) as a:
            yield i, a["z"], a["q"], int(a["offset"])


def causal(models, count=160):
    from banco67 import save, seeds

    rng = np.random.default_rng(67278)
    total = 0
    worst = [0.0, 0.0]
    for i in seeds("ajuste"):
        with np.load(ROOT / "ajuste" / f"{i}.npz", allow_pickle=False) as d:
            x = d["rgb"][: count - total]
        n = int(rng.integers(7, x.shape[1] - 2))
        other = x.copy()
        other[:, n:] = rng.integers(0, 256, other[:, n:].shape, dtype="u1")
        orig = run(models, x)
        for k, change in enumerate((other, x[:, :n])):
            test = run(models, change)
            delta = max(float(abs(a[:, :, :n] - b[:, :, :n]).max()) for a, b in zip(orig, test))
            worst[k] = max(worst[k], delta)
        total += len(x)
        if total == count:
            break
    result = dict(n=total, disturbed=worst[0], truncated=worst[1], device=DEVICE)
    print(result)
    assert total == count and max(worst) < 0.001
    save(ROOT / "Prefijos.json", result)


if __name__ == "__main__":
    torch.set_num_threads(3)
    models = [load(k) for k in range(3)]
    for name in sys.argv[1:]:
        if name == "causal":
            causal(models)
        else:
            predict(name.removeprefix("corte-"), models, name.startswith("corte-"))
