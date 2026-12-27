"""Mapas en coordenadas registradas. Cada toma se procesa de forma independiente."""

import numpy as np
from atlas80 import GRID
from scipy.ndimage import gaussian_filter1d


def regions():
    x, y = GRID.T
    radius = np.hypot(x, y)
    masks = [
        (radius <= 1.02) & (u * x > 0.085) & (v * y > 0.085)
        for u in (-1, 1)
        for v in (-1, 1)
    ]
    w = np.zeros((10, 150), np.float32)
    w[:6, :127] = np.stack(masks + [radius <= 0.65, (radius > 0.65) & (radius <= 1.02)])
    for i, (a, b) in enumerate(((127, 135), (135, 140), (140, 145), (145, 150))):
        w[i + 6, a:b] = 1
    return w / w.sum(1, keepdims=True)


MASK = regions()


def maps(raw):
    a = np.asarray(raw, np.float32)
    if a.ndim != 4 or a.shape[1:] != (39, 150, 4) or not np.isfinite(a).all():
        raise ValueError("Registro incompleto o no finito")
    rgb = a[..., :3]
    if (rgb < 0).any() or (rgb > 255).any():
        raise ValueError("Color fuera de escala")
    q = np.minimum(a[:, :1, :, 3], a[:, 1:, :, 3]).clip(0, 1)
    good = (rgb > 2) & (rgb < 253)
    w = (good[:, 1:] & good[:, :1]) * (0.1 + 0.9 * q[..., None])

    def pool(z):
        return (z.swapaxes(2, 3) @ MASK.T).swapaxes(2, 3)

    support = pool(w)
    change = np.log(rgb[:, 1:].clip(1) / rgb[:, :1].clip(1))
    shift = pool(w * change) / support.clip(1.0e-5)
    base = pool(rgb[:, :1])
    return shift, support, base


def corrected(m, ref):
    shift, support, base = m
    if ref == "falange":
        light = np.median(shift[:, :, 7:], axis=2)
        quality = np.median(support[:, :, 7:], axis=2)
    elif ref == "halo":
        light = shift[:, :, 6]
        quality = support[:, :, 6]
    else:
        raise ValueError(ref)
    tissue = shift[:, :, :6] - light[:, :, None]
    # En cada región se resta el desplazamiento logarítmico de su testigo.
    chroma = tissue[..., 1] - tissue[..., 0]
    green = tissue[..., 1]
    early = chroma[:, :3].mean(1, keepdims=True)
    direction = (chroma * early).sum(2) / (early**2).sum(2).clip(0.0005)
    initial = np.broadcast_to(early.mean(2), direction.shape)
    quality_rg = support[:, :, :6, :2].min(3)
    valid = ((quality_rg[:, :, :4] > 0.04).sum(2) >= 3) & (
        quality[:, :, :2].min(2) > 0.04
    )
    core = tissue[:, :, 4]
    stats = [
        core,
        tissue[:, :, 5],
        tissue[:, :, :4].mean(2),
        tissue[:, :, :4].std(2),
        light,
        quality,
        quality_rg,
        np.broadcast_to(base[:, :, 4], core.shape),
    ]
    for c in [chroma, green]:
        average = c.mean(2)
        first = c[:, :3].mean((1, 2))[:, None]
        stats += [
            c,
            np.stack(
                [
                    average,
                    c.std(2),
                    average / first.clip(0.015),
                    gaussian_filter1d(average, 1.5, axis=1),
                    gaussian_filter1d(average, 1.5, axis=1, order=1),
                ],
                2,
            ),
        ]
    x = np.concatenate(stats + [direction[:, :, None], initial[:, :, None]], axis=2)
    return x, valid, chroma


def chunks(raw, size=64):
    for i in range(0, len(raw), size):
        yield maps(raw[i : i + size])
