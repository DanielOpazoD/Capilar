"""Combinar evidencia por video. Ninguna entrada contiene etiquetas ni identificadores."""

from functools import lru_cache
import numpy as np
from banco82 import HERE
from experto80 import fit
from modelo77 import predict as tree
from rasgos77 import GRID, describe


def sigmoid(x):
    return 1 / (1 + np.exp(-np.clip(x, -30, 30)))


def families(v):
    # Doce redes en cuatro grupos, tres inicializaciones cada uno.
    p = v[:, :, :38]
    z = v[:, :, 38]
    phase = v[:, :, 39:]
    grouped = p.reshape(len(p), 4, 3, 38).mean(2)
    parts = [describe(grouped[:, k]) for k in range(4)]
    general = 0.32 * grouped[:, 0] + 0.68 * grouped[:, 1]
    expert = 0.32 * grouped[:, 2] + 0.68 * grouped[:, 3]
    mix = 0.68 * sigmoid((general @ GRID - 4) / 0.64)
    prob = general + (expert - general) * mix[:, None]
    times = p @ GRID
    mean = prob @ GRID
    c = describe(prob)
    # Evidencia acumulada de que la recuperación ya terminó.
    mean_phase = phase.mean(1)
    align = np.abs(mean_phase - prob.cumsum(1)).mean(1)
    readiness = mean_phase[:, -2:].mean(1)
    scatter = times.std(1)
    gate = z.mean(1)
    contrast = np.column_stack(
        [
            gate,
            z.std(1),
            z.min(1),
            z.max(1),
            sigmoid(z).mean(1),
            readiness,
            align,
            mean_phase[:, ::5],
            phase.std(1).mean(1),
            scatter,
            z.reshape(-1, 4, 3).mean(-1),
            times.reshape(-1, 4, 3).std(-1),
            abs((expert - general) @ GRID),
            abs(mean - c[:, 3]),
        ]
    )
    return c, np.column_stack([*parts, contrast]), gate, scatter, readiness, align


def features(z, old, phys, pred):
    c, s, gate, scatter, ready, align = families(pred)
    photon = phys.copy()
    photon[:, :, 3] = np.arcsinh(photon[:, :, 3])
    fit_time = np.median(photon[:, :, 0], axis=1)
    margin = np.median(photon[:, :, 3], axis=1)
    # Dos relojes previos y las cuatro hipótesis ópticas se evalúan en el mismo perfil.
    diff = np.abs(
        c[:, 1, None] - np.column_stack([z[:, 0], old[:, 12], old[:, 13], fit_time])
    )
    x = np.column_stack([c, s, z, old, photon.reshape(len(c), -1), diff, margin])
    assert np.isfinite(x).all()
    return x, c, gate, scatter, ready, align, margin


def learn(z, old, phys, pred, t):
    x, c, *_ = features(z, old, phys, pred)
    return fit(x, c, t)


@lru_cache
def weights():
    with np.load(HERE / "selector.npz") as f:
        return dict(f)


def votes(z, old, phys, pred, w):
    x, c, gate, scatter, ready, align, margin = features(z, old, phys, pred)
    lin = ((x - w["mu"]) / w["sd"]).clip(-4, 4) @ w["b"] + w["inter"][0]
    cls, close, reg, bias, long = [tree(x, w[f"t{i}"], w[f"v{i}"]) for i in range(5)]
    center = c[:, 1]
    corrected = center + bias
    learned = reg + 0.55 * sigmoid((reg - 5.8) / 0.45) * (long - reg)
    estimates = np.column_stack(
        [center, corrected, learned, z[:, 0], old[:, 12], old[:, 13]]
    )
    sd = estimates.std(1)
    med = np.median(estimates, 1)
    delta = np.abs(corrected - old[:, 12])
    return np.column_stack(
        [
            center,
            corrected,
            learned,
            med,
            z[:, 0],
            old[:, 12],
            c[:, 3],
            gate,
            scatter,
            ready,
            align,
            margin,
            lin,
            cls,
            close,
            sd,
            delta,
            c[:, 4],
            c[:, 5],
            old[:, 4],
            old[:, 8],
        ]
    )
