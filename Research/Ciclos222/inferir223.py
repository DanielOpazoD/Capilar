"""Predicciones de 223 para perfiles aislados. Las etiquetas no se leen al inferir."""

from functools import lru_cache
from pathlib import Path

import numpy as np
import torch

if __package__:
    from .train223 import Net
else:
    from train223 import Net

WEIGHTS = Path(__file__).resolve().parent / "nube/pesos"


@lru_cache(maxsize=8)
def network(i):
    m = Net(i)
    with np.load(WEIGHTS / f"{i}.npz", allow_pickle=False) as f:
        m.load_state_dict({k: torch.from_numpy(f[k]) for k in f}, strict=True)
    return m.eval()


@torch.inference_mode()
def infer(x):
    """[n,38,92] → [n,4,156], orden 213. Cada familia promedia dos semillas."""
    x = torch.as_tensor(x, dtype=torch.float32)
    if x.ndim != 3 or x.shape[1:] != (38, 92) or not torch.isfinite(x).all():
        raise ValueError("Se requieren perfiles finitos [n,38,92].")
    if not len(x):
        return np.empty((0, 4, 156), dtype=float)
    blocks = []
    for d in x.split(80):
        samples = []
        for i in range(8):
            logits, risk, _, _, near, q = network(i)(d, aux=True, optical=True)
            samples.append(
                torch.cat(
                    [
                        logits.softmax(1),
                        risk.sigmoid(),
                        near.sigmoid()[:, None],
                        q.flatten(1),
                    ],
                    1,
                )
            )
        blocks.append(torch.stack(samples, 1).numpy())
    z = np.concatenate(blocks).astype(float)
    if z.shape != (len(x), 8, 156) or not np.isfinite(z).all():
        raise ValueError("Salida inválida")
    if np.any(z[:, :, 39] > z[:, :, 40] + 2e-6) or np.any(
        z[:, :, 40] + z[:, :, 38] > 1 + 2e-6
    ):
        raise ValueError("Inversión de probabilidades de suficiencia")
    return z.reshape(len(x), 4, 2, 156).mean(2)
