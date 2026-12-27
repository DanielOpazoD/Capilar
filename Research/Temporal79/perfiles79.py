"""Señales de una sola maniobra. No se conoce la intervención ni su pareja."""

import numpy as np
from rasgos77 import describe, GRID
from puerta78 import design


def temporal(x):
    # Dos referencias anatómicas y dos cromáticas. La dirección de blanqueamiento
    # se estima localmente en la primera ventana de tejido observado.
    center = x[..., :3]
    fields = [center - x[..., 6:9], center - x[..., 3:6], x[..., 18:20], x[..., 20:23]]
    cols = []
    for field in fields:
        init = np.mean(field[:, :4], axis=1, keepdims=True)
        power = np.sum(init * init, -1)
        w = power / (power + 48)
        frac = np.sum(field * init, -1) / (power + 6)
        # El residuo ortogonal ayuda a distinguir luz de absorción.
        err = np.linalg.norm(field - frac[..., None] * init, axis=-1)

        def aggregate(a):
            return np.sum(w * a, axis=2) / (w.sum(2) + 1e-4)

        u = aggregate(frac)
        core = frac[:, :, :5].mean(2)
        ring = frac[:, :, 5:].mean(2)
        tail = u[:, -5:].mean(1)
        mid = u[:, 18:22].mean(1)
        # Contrastar desaceleración, continuidad y evolución diferencial.
        grad = u[:, 4:] - u[:, :-4]
        spatial = np.std(frac[:, -5:].mean(1), 1)
        trend = frac[:, -5:].mean(1) - frac[:, -13:-8].mean(1)
        cols += [
            np.mean(w, (1, 2)),
            np.std(np.diff(u, axis=1), axis=1),
            mid,
            tail,
            mid - tail,
            grad[:, -6:].mean(1),
            grad[:, -6:].std(1),
            (trend < 0).mean(1),
            spatial,
            (frac[:, -5:].mean(1) < 0.1).mean(1),
            aggregate(err)[:, -5:].mean(1),
            aggregate(err)[:, -5:].std(1),
            (core - ring)[:, -5:].mean(1),
            (core - ring)[:, -13:-8].mean(1),
            np.mean(abs(core - ring), 1),
            np.min(u[:, 22:], axis=1),
            np.min(u[:, 22:] + np.abs(GRID[None, 22:] - 8) * 0.025, axis=1),
        ]
        for z in (18, 22, 26, 30, 34):
            cols += [u[:, z : z + 4].mean(1), u[:, z : z + 4].std(1)]
    return np.stack(cols, 1)


def features(x, p):
    base = design(x, p)
    a = np.vstack([temporal(x[i : i + 128].astype("f")) for i in range(0, len(x), 128)])
    cond = p[:, :, :38] / np.maximum(1e-8, 1 - p[:, :, 38:])
    b = np.hstack(
        [
            describe(p.mean(1)),
            describe(p[:, 1::3].mean(1)),
            np.quantile(1 - p[:, :, 38], [0.1, 0.5, 0.9], axis=1).T,
            np.quantile(cond @ GRID, [0.1, 0.5, 0.9], axis=1).T,
            cond.mean(1)[:, 20:],
            cond.std(1)[:, 20:],
        ]
    )
    return np.hstack([base, a, b])


def clocks(p):
    # Mediana condicional y centro del intervalo de 1 s más probable.
    c = describe(p.mean(1))
    slow = describe(p[:, 1::3].mean(1))
    parts = np.stack([describe(p[:, i : i + 9].mean(1)) for i in range(0, 27, 9)], 1)
    floor = np.quantile(1 - p[:, :, 38], 0.2, axis=1)
    return np.column_stack(
        [
            c[:, 0],
            c[:, 1],
            c[:, 2],
            c[:, 3],
            c[:, 4],
            c[:, 5],
            slow[:, 2],
            slow[:, 3],
            floor,
            parts[:, :, 2].std(1),
            parts[:, :, 0].min(1),
        ]
    )
