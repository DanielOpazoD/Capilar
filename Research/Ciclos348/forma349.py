"""Forma cromática de la misma región, anclada solo en el comienzo visible."""

from functools import lru_cache

import numpy as np
from conjunto344 import prepare
from lector346 import coef
from scipy.ndimage import gaussian_filter1d
from tejido343 import counterfactual, load


@lru_cache
def membership():
    from atlas80 import GRID

    nearest = np.argmin(np.linalg.norm(GRID[:, None] - GRID[None, :13], axis=2), axis=1)
    parts = np.eye(13)[nearest]
    assert parts.shape == (127, 13) and np.all(parts.sum(0) > 0)
    return parts


def smooth(x):
    return gaussian_filter1d(x, 0.92, axis=0, mode="nearest")


def local(a, gain, linear=False):
    # La salida de la captura está en log RGB relativo al reposo bajo la luz estimada.
    expected, d = counterfactual(a, gain)
    if linear:
        # Diagnóstico separado. Deshacer la ganancia de cámara en el código RGB
        # y aproximar la luz lineal con una potencia fija, sin conocer gamma real.
        observed = (a["rgb"][1:, :127] + 0.5) * np.exp(-gain[:, None, :] / 100)
        rest = a["rgb"][:1, :127] + 0.5
        d = 100 * ((observed / 255.5) ** 2.2 - (rest / 255.5) ** 2.2)
    x = d[:, :, 1:] - d[:, :, :1]
    gr, br = np.moveaxis(x, 2, 0)
    # Rechazo suave de reflejos y de parches de registro impreciso.
    quality = np.clip(a["reg"].astype(float), 0, 1)
    clip = (a["rgb"][1:, :127] >= 250).any(2) | (expected >= 250).any(2)
    good = (0.24 + quality) * (1 - 0.65 * clip)
    weights = membership()

    def aggregate(u):
        # Conservar contraste local sin dejar dominar a un solo píxel extremo.
        center = np.median(u, axis=1, keepdims=True)
        mad = np.median(abs(u - center), axis=1, keepdims=True)
        dif = np.clip(u - center, -(3 * mad + 1.5), 3 * mad + 1.5)
        return ((center + dif) * good) @ weights / (good @ weights)

    g, b = aggregate(gr), aggregate(br)
    s = 0.74 * g + 0.26 * b
    return s, g, b, clip.mean()


def scale(s):
    # Las primeras cuatro ventanas tienen centros en 0,5–1,25 s. Ninguna referencia final.
    early = np.percentile(s[:4], 75, axis=0)
    a = np.maximum(0.78 * early + 0.22 * np.median(early), 0)
    # Diferencias de segundo orden de alta frecuencia tras quitar el cambio común.
    residual = s - np.median(s, axis=1, keepdims=True)
    noise = np.median(abs(np.diff(residual, n=2, axis=0)), axis=0) / 1.65
    noise = np.maximum(0.60, 0.55 * noise + 0.45 * np.median(noise))
    norm = np.hypot(a, 2.5 * noise)
    return norm, a, noise


def representation(s, g, b, den, floor):
    q = np.clip(s / den, -1.25, 2.25)
    # 13 trayectorias locales, 10 resúmenes espaciales y 10 de forma.
    zones = smooth(q)
    med = np.median(q, 1)
    mid = smooth(med)
    logdiff = np.gradient(smooth(np.median(np.log(np.maximum(s, 0) + 2.5 * floor), 1)))
    core = np.median(zones[:, :5], 1)
    outer = np.median(zones[:, 5:], 1)
    p10, p25, p75, p90 = np.percentile(zones, [10, 25, 75, 90], axis=1)
    slope = np.gradient(zones, axis=0)
    stats = [
        med,
        mid,
        core,
        outer,
        p10,
        p25,
        p75,
        p90,
        core - outer,
        p75 - p25,
        np.median(g / den, 1),
        np.median(b / den, 1),
        np.gradient(mid),
        np.gradient(np.gradient(mid)),
        logdiff,
        np.median(slope, 1),
        np.median(abs(slope), 1),
        np.gradient(core),
        np.gradient(outer),
        np.median(abs(q - zones), 1),
    ]
    out = np.column_stack([zones, *stats])
    assert out.shape == (38, 33) and np.isfinite(out).all()
    return out.astype("f")


@lru_cache
def known():
    return coef()


def view(a):
    z = prepare(a, known())
    s, g, b, clip = local(a, z["gain"])
    den, amp, noise = scale(s)
    shape = representation(s, g, b, den, noise)
    plain = representation(s, g, b, np.full(13, 25.0), np.full(13, 1.0))
    snr = amp / noise
    return {
        "shape": shape,
        "plain": plain,
        "x": z["x"],
        "start": z["start"],
        "support": z["support"],
        "conflict": z["conflict"],
        "snr": np.median(snr),
        "fraction": np.mean(snr >= 3),
        "amplitude": np.median(amp),
        "noise": np.median(noise),
        "clip": clip,
        "tail": np.median(shape[-6:, 14]),
        "late": np.median(shape[-6:, 25]),
        "spread": np.median(shape[-6:, 22]),
        "quality": np.median(a["reg"]),
    }


def inputs(rows, folder):
    # El nombre solo permite abrir el archivo y verificar la huella.
    data = []
    for r in rows:
        v = load(folder / (r["key"] + ".json"), r["sha"])
        data.append(view(v) if v else None)
    first = next(x for x in data if x is not None)
    out = {
        k: np.array([v[k] if v else np.zeros_like(e) for v in data], dtype="f")
        for k, e in first.items()
    }
    out["valid"] = np.array([bool(v) for v in data])
    return out
