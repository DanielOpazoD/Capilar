"""Contrastar los relojes aprendidos con y sin una perturbación de luz común."""

from functools import lru_cache
from pathlib import Path

import numpy as np
import torch
from train294 import Net, geometry

ROOT = Path(__file__).resolve().parent
AXIS = 0.5 + np.arange(38) * 0.25


@lru_cache(None)
def network(i):
    with np.load(ROOT / f"nube/pesos/color{i}.npz", allow_pickle=False) as f:
        net = Net()
        net.load_state_dict({k: torch.from_numpy(f[k]) for k in f.files})
    return net.eval()


def perturb(x):
    # Una deriva radial común a halo, falange y pulpejo, con intensidad decreciente.
    p = x.copy()
    axis = AXIS[None, :, None, None] / 9.9
    spatial = np.exp(-0.5 * (geometry().numpy() ** 2).sum(1) / 1.7**2)
    tint = np.array([0.065, -0.065, 0])
    p[:, :, 14:66].reshape(-1, 38, 13, 4)[..., :3] += (
        axis * spatial[None, None, :, None] * tint
    )
    p[:, :, :14].reshape(-1, 38, 2, 7)[..., :3] += (
        axis * np.array([0.6, 0.3])[None, None, :, None] * tint
    )
    return p


@torch.inference_mode()
def estimate(x, indices):
    out = []
    for i in indices:
        logits, mean, sigma = network(i)(torch.as_tensor(x, dtype=torch.float32))
        prob = logits.softmax(1).numpy()[:, :38].astype(float)
        p = prob.sum(1)
        wt = prob / p[:, None].clip(1e-10)
        t = wt @ (AXIS - 0.125)
        std = (wt * ((AXIS - 0.125) - t[:, None]) ** 2).sum(1) ** 0.5
        out.append(
            np.stack(
                [
                    p,
                    t,
                    std,
                    mean.numpy()[:, -5:].mean(1),
                    sigma.numpy()[:, -5:].mean(1),
                ],
                1,
            )
        )
    return np.stack(out, axis=1)


def predict(x):
    v = estimate(np.concatenate([x, perturb(x)]), range(8))
    real, altered = np.split(v, 2)
    p, t, width, tail, noise = np.moveaxis(real, 2, 0)
    return {
        "confidence": p.mean(1),
        "date": np.median(t, 1),
        "sd": t.std(1),
        "width": np.sqrt((width**2).mean(1) + t.var(1)),
        "tail": tail.mean(1),
        "probed": altered[:, :, 0].mean(1),
        "sensitivity": np.median(abs(t - altered[:, :, 1]), 1),
        "noise": noise.mean(1),
    }
