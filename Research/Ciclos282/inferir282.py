"""Predicciones de 282 para perfiles aislados. Las etiquetas no se leen al inferir."""

from functools import lru_cache
from pathlib import Path

import numpy as np
import torch

if __package__:
    from .train282 import Net
else:
    from train282 import Net

WEIGHTS = Path(__file__).resolve().parent / "nube/pesos"


@lru_cache(maxsize=8)
def network(i):
    m = Net(i)
    with np.load(WEIGHTS / f"{i}.npz", allow_pickle=False) as f:
        m.load_state_dict({k: torch.from_numpy(f[k]) for k in f}, strict=True)
    return m.eval()


@torch.inference_mode()
def individuales(x, include_markers=False):
    """Detalle, curva y riesgo por red, sin combinar semillas."""
    x = torch.as_tensor(x, dtype=torch.float32)
    if x.ndim != 3 or x.shape[1:] != (38, 92) or not torch.isfinite(x).all():
        raise ValueError("Se requieren perfiles finitos [n,38,92].")
    if not len(x):
        empty = np.empty((0, 8, 158)), np.empty((0, 8, 38, 3)), np.empty((0, 8, 3))
        return (*empty, np.empty((0, 8, 38, 3))) if include_markers else empty
    blocks = []
    curves = []
    risks = []
    markers = []
    for d in x.split(80):
        samples = []
        c = []
        r = []
        m = []
        for i in range(8):
            output = network(i)(
                d,
                aux=True,
                optical=True,
                diagnostics=True,
                uncertainty=True,
                report_markers=include_markers,
            )
            logits, risk, _, _, near, q, ready, sensitive, curve, shared, _ = output[
                :11
            ]
            if include_markers:
                m.append(output[11].sigmoid())
            c.append(curve)
            r.append(shared)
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
        curves.append(torch.stack(c, 1).numpy())
        risks.append(torch.stack(r, 1).numpy())
        if include_markers:
            markers.append(torch.stack(m, 1).numpy())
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
    response = np.concatenate(curves).astype(float)
    risk = np.concatenate(risks).astype(float)
    if (
        not np.isfinite(response).all()
        or not np.isfinite(risk).all()
        or not (response[..., 1] > 0).all()
    ):
        raise ValueError("Curva o riesgo inválido")
    if include_markers:
        reported = np.concatenate(markers).astype(float)
        if not np.isfinite(reported).all():
            raise ValueError("Salida de marcadores no finita.")
        return z, response, risk, reported
    return z, response, risk


def individuos(x):
    return individuales(x)[0]


def juntos(x):
    """Detalle [N,4,158], déficit [N,4,38,3] y riesgo compartido [N,4,3].

    Curva por ventana: media del déficit, desviación total, P(déficit ≤0,10).
    Riesgo: desfase >0,5 s del mismo signo condicionado al cruce, decisión
    binaria errada en ambas vistas y sesgo común de cola >0,02 del mismo signo.
    """
    return combine(*individuales(x))


def completa(x):
    """Detalle, curva, riesgo compartido y marcadores en una pasada de las ocho redes."""
    z, c, r, markers = individuales(x, include_markers=True)
    return *combine(z, c, r), markers.reshape(len(x), 4, 2, 38, 3).mean(2)


def combine(z, c, r):
    n = len(z)
    c = c.reshape(n, 4, 2, 38, 3)
    center = c[..., 0].mean(2)
    variance = (c[..., 1] ** 2 + (c[..., 0] - center[:, :, None, :]) ** 2).mean(2)
    output = np.stack([center, np.sqrt(variance), c[..., 2].mean(2)], -1)
    return z.reshape(n, 4, 2, 158).mean(2), output, r.reshape(n, 4, 2, 3).mean(2)


def detalle(x):
    """[n,38,92] → [n,4,158]. Incluye P(meseta) y sensibilidad al verde, igual que 242."""
    return individuos(x).reshape(len(x), 4, 2, 158).mean(2)


def infer(x):
    """Mismo contrato que 242. [n,38,92] → [n,4,156]."""
    return detalle(x)[:, :, :156].copy()


@torch.inference_mode()
def marcadores(x):
    """[N,4,38,3]. Probabilidad de cruce acumulado, cruce en 1 s y déficit cercano plano.

    El marcador se calcula a partir de las ventanas recibidas hasta el instante de salida.
    No constituye una clasificación clínica de una detención.
    """
    x = torch.as_tensor(x, dtype=torch.float32)
    if x.ndim != 3 or x.shape[1:] != (38, 92) or not torch.isfinite(x).all():
        raise ValueError("Se requieren perfiles finitos [n,38,92].")
    if not len(x):
        return np.empty((0, 4, 38, 3), dtype=float)
    result = []
    for block in x.split(80):
        values = torch.stack([network(i).prefix(block).sigmoid() for i in range(8)], 1)
        result.append(values.numpy())
    markers = np.concatenate(result).astype(float).reshape(len(x), 4, 2, 38, 3).mean(2)
    if not np.isfinite(markers).all():
        raise ValueError("Salida de marcadores no finita.")
    return markers
