"""Perturbaciones fuera del entrenamiento, en celdas de la malla óptica."""

import numpy as np


def act(x, kind):
    """Banda vertical, parpadeo cromático, corrupción o ausencia en una zona."""
    z = x.copy()
    rgb = z[:, :, 248:348].reshape(len(x), 19, 25, 4)
    idx = np.arange(len(x))[:, None]
    cells = (np.arange(len(x)) * 11 + 7) % 25
    ids = (
        cells[:, None] % 5 + 5 * np.arange(5)[None, :]
        if kind == "banda"
        else cells[:, None]
    )
    times = np.arange(12, 16)
    mask = np.zeros((len(x), 19, 25), bool)
    mask[idx[:, :, None], times[None, None, :], ids[:, :, None]] = True
    mask &= rgb[..., 3] > 0.5
    if kind == "sinZona":
        rgb[mask] = 0
    elif kind == "banda":
        rgb[mask, :3] += np.array([0.047, 0.051, 0.049])
    elif kind == "parpadeo":
        rgb[mask, :3] += np.where(
            np.indices(mask.shape)[1][mask, None] % 2, 1, -1
        ) * np.array([0.021, 0.064, -0.019])
    elif kind == "intercambio":
        rgb[mask, :3] = np.roll(rgb, 12, axis=2)[mask, :3]
    else:
        raise ValueError(kind)
    return z, mask


def regions(x):
    """Retirar sucesivamente cuatro grupos espaciales. Ninguna etiqueta interviene."""
    from zonas516 import predict

    out = []
    row, col = np.indices((5, 5))
    for k in range(4):
        v = x.copy()
        ix = np.flatnonzero((row % 2) * 2 + col % 2 == k)
        v[:, 251 + 4 * ix] = 0
        a = predict(v)
        out.append([a["time"], a["event"], a.get("end"), a["confirmed"]])
    return out
