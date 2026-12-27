"""Predicciones de 252 para perfiles aislados. Las etiquetas no se leen al inferir."""

from functools import lru_cache
from pathlib import Path

import numpy as np
import torch

if __package__:
    from .train252 import Net
else:
    from train252 import Net

WEIGHTS = Path(__file__).resolve().parent / "nube/pesos"


@lru_cache(maxsize=8)
def network(i):
    m = Net(i)
    with np.load(WEIGHTS / f"{i}.npz", allow_pickle=False) as f:
        m.load_state_dict({k: torch.from_numpy(f[k]) for k in f}, strict=True)
    return m.eval()


@torch.inference_mode()
def individuos(x, *, foundation=False):
    """[n,38,92] → [n,8,158]. Una salida por red, sin combinar las semillas."""
    x = torch.as_tensor(x, dtype=torch.float32)
    if x.ndim != 3 or x.shape[1:] != (38, 92) or not torch.isfinite(x).all():
        raise ValueError("Se requieren perfiles finitos [n,38,92].")
    if not len(x):
        return np.empty((0, 8, 158), dtype=float)
    blocks = []
    for d in x.split(80):
        samples = []
        for i in range(8):
            logits, risk, _, _, near, q, ready, sensitive = network(i)(
                d, aux=True, optical=True, diagnostics=True, foundation=foundation
            )
            samples.append(
                torch.cat(
                    [
                        logits.softmax(1),
                        risk.sigmoid(),
                        near.sigmoid()[:, None],
                        q.flatten(1),
                        ready[:, None],
                        sensitive[:, None],
                    ],
                    1,
                )
            )
        blocks.append(torch.stack(samples, 1).numpy())
    z = np.concatenate(blocks).astype(float)
    if z.shape != (len(x), 8, 158) or not np.isfinite(z).all():
        raise ValueError("Salida inválida")
    if np.any(z[:, :, 39] > z[:, :, 40] + 2e-6) or np.any(
        z[:, :, 40] + z[:, :, 38] > 1 + 2e-6
    ):
        raise ValueError("Inversión de probabilidades de suficiencia")
    if (
        np.any(z[:, :, 156] + z[:, :, 38] > 1 + 2e-6)
        or np.any(z[:, :, 41] > z[:, :, 38] + 2e-6)
        or not ((0 <= z[:, :, 157]) & (z[:, :, 157] <= 1)).all()
    ):
        raise ValueError("Diagnóstico fuera de rango")
    return z


def detalle(x):
    """[n,38,92] → [n,4,158]. Incluye P(meseta) y sensibilidad al verde, igual que 250."""
    return individuos(x).reshape(len(x), 4, 2, 158).mean(2)


def infer(x):
    """Mismo contrato que 250. [n,38,92] → [n,4,156]."""
    return detalle(x)[:, :, :156].copy()


def base(x):
    """Reloj subyacente sin aplicar la corrección. El diagnóstico de sensibilidad se entrenó con la decisión corregida."""
    return individuos(x, foundation=True).reshape(len(x), 4, 2, 158).mean(2)
