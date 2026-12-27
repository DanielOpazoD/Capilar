"""Controles mecanísticos en selección 143. No constituyen evaluación externa."""

import json

import numpy as np
import torch
from senales301 import AXIS, CACHE, ROOT, model
from train300 import geometry, intervene


def crossing(curve):
    below = curve <= 0.1
    i = below.argmax(1).clip(1)
    ids = np.arange(len(i))
    a, b = curve[ids, i - 1], curve[ids, i]
    t = AXIS[i - 1] + 0.25 * ((a - 0.1) / (a - b).clip(1.0e-8)).clip(0, 1)
    return np.where(below.any(1), t, np.nan)


def timing(date, y):
    err = abs(date - y)
    return {
        "n": len(err),
        "missing": int(np.isnan(err).sum()),
        "hit": int((err < 0.5).sum()),
        "mae": float(np.nanmean(err)),
        "bias": float(np.nanmean(date - y)),
        "large": int((err >= 1).sum()),
    }


@torch.inference_mode()
def measure(x, swapped, u):
    altered, field = intervene(x, u, geometry())
    runs = [model(i)(torch.cat([x, altered, swapped])) for i in range(8)]
    p = torch.stack([o[0].sigmoid() for o in runs[:4]]).mean(0).reshape(3, -1)
    t = torch.stack([o[0][:, 1] for o in runs[4:]]).mean(0).reshape(3, -1)

    def energy(q):
        return q[:, :, 2:].square().mean((1, 2, 3)).numpy()

    est = torch.stack([runs[i][2] for i in [2, 3, 6, 7]]).mean(0)
    normal, perturbed, _ = est.chunk(3)
    return np.column_stack(
        [p.numpy().T, t.numpy().T, energy(field), energy(field - (perturbed - normal))]
    )


def run():
    torch.set_num_threads(1)
    with np.load(CACHE / "nube/banco300.npz") as f:
        x = f["verifica_x"]
        y = f["verifica_label"]
    seed = np.load(CACHE.parent / "ciclos186/z143.npz")["seed"]
    assert len(seed) == len(y)
    rng = np.random.default_rng(302)
    active = (y[:, 0] > 0) & (y[:, 1] >= 6) & (y[:, 1] < 8) & (y[:, 5] > 0)
    ids = np.flatnonzero(active & (y[:, 2] >= 0))
    times = y[ids, 1]
    controls = y[ids, 2].astype(int)
    joint = np.concatenate([ids, controls])
    assert not y[controls, 0].any()
    donors = rng.permutation(joint)
    for i in np.flatnonzero(seed[joint] == seed[donors]):
        donors[i] = rng.choice(joint[seed[joint] != seed[joint[i]]])
    assert (seed[joint] != seed[donors]).all()
    swapped = x[joint].copy()
    swapped[:, :, :14] = x[donors, :, :14]
    u = rng.uniform(size=(len(ids), 16)).astype("f")
    inputs = [torch.tensor(t) for t in (x[joint], swapped, np.vstack([u, u]))]
    result = np.concatenate(
        [measure(*[v[i : i + 48] for v in inputs]) for i in range(0, len(joint), 48)]
    )
    left, right = np.split(result, 2)
    z = {
        "ideal": timing(crossing(y[ids, 6:44]), times),
        "controlCrossings": int(np.isfinite(crossing(y[controls, 6:44])).sum()),
        "pairs": len(ids),
        "hands": len(np.unique(seed[ids])),
        "unadjustedRMSE": float(np.sqrt(result[:, 6].mean())),
        "adjustedRMSE": float(np.sqrt(result[:, 7].mean())),
    }
    for j, name in enumerate(["original", "light", "swapped"]):
        z[name] = {
            "timing": timing(left[:, 3 + j], times),
            "ordered": int((left[:, j] > right[:, j]).sum()),
            "controls95": int((right[:, j] > 0.95).sum()),
            "active95": int((left[:, j] > 0.95).sum()),
            "shift": float(np.median(abs(left[:, 3 + j] - left[:, 3]))),
        }
    (ROOT / "Prueba302.json").write_text(
        json.dumps(z, indent=2, allow_nan=False) + "\n"
    )
    print(z)


if __name__ == "__main__":
    run()
