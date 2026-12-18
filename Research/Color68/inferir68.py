"""Leer colores y relojes. La red recibe únicamente muestras de la imagen y su referencia estimada."""

import os
import sys
import time

import numpy as np
import torch
from relevo67 import read

from banco68 import HERE, ROOT, TEST, save, sha
from red68 import Net, decoded

DEVICE = os.getenv("DEVICE68", "mps" if torch.backends.mps.is_available() else "cpu")
KEYS = ("base", "delta", "d", "noise", "q")


def weights():
    return {
        p.name: sha(p)
        for p in (
            HERE / "red68.py",
            HERE / "inferir68.py",
            HERE / "muestras68.py",
            *[HERE / f"pesos/color{k}.npz" for k in range(3)],
        )
    }


def load(device=DEVICE):
    records = read(HERE / "Entrenamiento.json")
    models = []
    for i in range(3):
        path = HERE / f"pesos/color{i}.npz"
        assert records[i]["model"] == sha(HERE / "red68.py") and records[i]["sha256"] == sha(path)
        m = Net(i)
        with np.load(path, allow_pickle=False) as z:
            m.load_state_dict({k: torch.from_numpy(v) for k, v in z.items()}, strict=True)
        models.append(m.to(device).eval())
    return models


@torch.inference_mode()
def run(models, pix, rest):
    device = next(models[0].parameters()).device
    assert pix.shape[2:] == rest.shape[1:] == (40, 3)
    p, r = (torch.from_numpy(np.ascontiguousarray(a, dtype="f")).to(device) for a in (pix, rest))
    values = [decoded(m(p, r)) for m in models]
    result = {
        k: torch.stack(v, 1).cpu().numpy() for k, v in zip(KEYS, zip(*values, strict=True), strict=True)
    }
    if not all(np.isfinite(a).all() for a in result.values()):
        raise ValueError("Predicción no finita")
    return result


def groups(meta):
    i = 0
    while i < len(meta):
        seed = meta[i]["seed"]
        j = i + 1
        while j < len(meta) and meta[j]["seed"] == seed:
            j += 1
        yield i, seed, meta[i:j]
        i = j


def predict(name, models):
    t = time.monotonic()
    target = ROOT / "color"
    target.mkdir(exist_ok=True)
    rows = read(ROOT / f"{name}.json")
    paths = []
    for i, seed, rr in groups(rows):
        with np.load(ROOT / f"puntos/{seed}.npz", allow_pickle=False) as f:
            p, r = f["pix"], f["rest"]
        assert p.shape[:2] == (len(rr), rr[0]["frames"])
        pad = np.zeros((len(p), 64, 40, 3), "f")
        pad[:, : p.shape[1]] = p
        paths.append((seed, pad, r, p.shape[1]))
        if sum(len(x[1]) for x in paths) >= 48 or i + len(rr) == len(rows):
            result = run(
                models, np.concatenate([x[1] for x in paths]), np.concatenate([x[2] for x in paths])
            )
            start = 0
            for key, x, _, n in paths:
                np.savez(
                    target / f"{key}.npz",
                    **{k: v[start : start + len(x), :, :n] for k, v in result.items()},
                )
                start += len(x)
            paths = []
    save(target / f"{name}.json", dict(files=weights(), device=DEVICE))
    print(name, DEVICE, len(rows), round(time.monotonic() - t, 2), flush=True)


def stability(models):
    rng = np.random.default_rng(68049)
    maxChange = maxCut = maxShort = 0.0
    n = 0
    for _, seed, _ in groups(read(ROOT / "ajuste.json")):
        with np.load(ROOT / f"puntos/{seed}.npz", allow_pickle=False) as f:
            x, r = f["pix"], f["rest"]
        j = int(rng.integers(21, x.shape[1] - 2))
        pert = x.copy()
        pert[:, j:] = rng.uniform(0, 255, pert[:, j:].shape)
        a = run(models, x, r)
        for full in [True, False]:
            b = run(models, pert if full else x[:, :j], r)
            value = max(float(abs(a[k][:, :, :j] - b[k][:, :, :j]).max()) for k in KEYS)
            if full:
                maxChange = max(maxChange, value)
            else:
                maxCut = max(maxCut, value)
        # Alterar todo el pasado anterior a la ventana, manteniendo la referencia ya estimada.
        other = x.copy()
        other[:, : j - 3] = rng.uniform(0, 255, other[:, : j - 3].shape)
        c = run(models, other, r)
        maxShort = max(maxShort, float(abs(c["delta"][:, :, j:] - a["delta"][:, :, j:]).max()))
        n += len(x)
        if n >= 156:
            break
    assert max(maxChange, maxCut, maxShort) < 0.002
    result = dict(films=n, modified=maxChange, truncated=maxCut, short=maxShort)
    save(ROOT / "Causal.json", result)
    print(result, flush=True)


if __name__ == "__main__":
    torch.set_num_threads(3)
    nets = load()
    for name in sys.argv[1:]:
        if name in (*TEST, "historico", "factores"):
            assert (HERE / "Politica.json").exists()
        if name == "causal":
            stability(nets)
        else:
            predict(name, nets)
