"""Registro óptico por cierres. No se usan metadatos del simulador."""

from functools import lru_cache
from pathlib import Path

import atlas80
import cv2 as cv
import numpy as np
from inferir67 import load
from registro67 import align
from reposo69 import GRID, at, energy

CLOSE = 0.625 + 0.25 * np.arange(38)


@lru_cache(maxsize=1)
def tracker():
    atlas80.torch.set_num_threads(1)
    cv.setNumThreads(1)
    return [load(i, device="cpu") for i in range(3)]


def retirada(t, x):
    """Procesa las muestras de 100 ms por orden, deteniéndose al confirmar la salida."""
    if len(t) < 8 or t[-1] < 1.6:
        return None
    ids = at(t, np.arange(0, min(30.1, t[-1] + 1.0e-8), 0.10))
    u = t[ids]

    def image(k):
        return x[ids[k]].astype("f")

    def distance(a, b):
        return float(energy((a - b)[None])[0])

    resting = np.median([image(i) for i in range(5)], axis=0)
    cut = max(4.0, 2.8 * max(distance(image(i), resting) for i in range(5)))
    last = False
    for i in range(5, len(ids)):
        now = distance(image(i), resting) > cut
        if now and last:
            break
        last = now
    else:
        return None
    i -= 1
    before = u[i] - 0.49
    if before < 0.43 or np.count_nonzero(t <= before) < 6:
        return None
    stable = np.flatnonzero((u >= u[i] + 0.50) & (u <= u[i] + 0.97))
    if len(stable) < 3:
        return None
    hold = np.median([image(k) for k in stable], axis=0)
    contrast = distance(hold, resting)
    if contrast < max(6.0, 1.45 * cut):
        return None
    threshold = max(
        3.0, 0.125 * contrast, 2.3 * max(distance(image(k), hold) for k in stable)
    )
    last = False
    for k in range(stable[-1] + 1, len(ids)):
        now = distance(image(k), hold) > threshold
        if last and now:
            break
        last = (
            now
            and (u[k] > u[i] + 1.02)
            and distance(image(k), image(k - 1)) > max(3.0, 0.14 * contrast)
        )
    else:
        return None
    j = k - 1
    # Sólo hasta la confirmación gruesa. El primer par nativo fija el instante.
    ref = np.flatnonzero((u >= u[j] - 0.72) & (u <= u[j] - 0.32))
    if not len(ref):
        return None
    previous = np.median([image(h) for h in ref], axis=0)
    last = False
    for p in range(int(np.searchsorted(t, u[j] - 0.46)), int(ids[k]) + 1):
        now = distance(x[p].astype("f"), previous) > max(2.7, 0.085 * contrast)
        if last and now:
            break
        last = now
    else:
        return None
    start = t[max(0, p - 2)]
    # La fecha de la primera desviación y la de su confirmación son distintas.
    # El muestreo de 100 ms queda decidido cuando se lee el primer sello
    # igual o posterior al instante solicitado.
    confirm = t[np.searchsorted(t, k * 0.10 - 1.0e-8)]
    if start - u[i] < 1.08 or confirm >= start + CLOSE[0] - 1e-8:
        return None
    return {
        "start": float(start),
        "before": float(before),
        "enter": float(u[i]),
        "confirmed": float(confirm),
    }


def calendario(t, seg):
    start = seg["start"]
    q = start + GRID
    q[:4] = np.linspace(0.0, seg["before"], 4)
    q[4:6] = seg["enter"] + np.array([0.02, 0.24])
    q[6:12] = np.linspace(min(seg["enter"] + 0.54, start - 0.35), start - 0.25, 6)
    ids = at(t, q)
    if (np.diff(ids) <= 0).any() or (t[ids[14:]] >= start + CLOSE - 1.0e-8).any():
        return None
    return ids


OFFSETS = np.stack(
    np.meshgrid(np.arange(-16, 17, 4), np.arange(-16, 17, 4)), 2
).reshape(-1, 2)


def local_grid(initial):
    center = initial.mean(0)
    grid = (center + OFFSETS).astype("f")
    radius = np.linalg.norm(OFFSETS, axis=1)
    keep = (
        (grid[:, 0] > 1)
        & (grid[:, 0] < 46)
        & (grid[:, 1] > 1)
        & (grid[:, 1] < 78)
        & (radius >= 4)
        & (radius <= 19)
    )
    return center, grid[keep]


def coordenadas(y, z, modo="directo"):
    """El modelo 67 usa convoluciones por cuadro y retardos no negativos."""
    prior = np.median(z[:, 14, :, 5:7], axis=0)
    xy = z[:, :, :, :2].mean(axis=0)
    xy[:4] = prior
    gray = np.rint(y[..., 2] * 0.7 + y[..., 1] * 0.3).astype("u1")
    for i in range(15, len(xy)):
        base = 14 if modo != "arrastre" else i - 1
        initial = xy[base]
        center, grid = local_grid(initial)
        if len(grid) < 4:
            continue
        anchor, support = align(gray[base], gray[i], grid, center, initial)
        if support < 4:
            continue
        diff = xy[i] - anchor
        discrepancy = np.linalg.norm(diff.mean(0))
        trust = 0.36 / (1 + (discrepancy / 1.50) ** 4)
        xy[i] = anchor + trust * diff
    return {"xy": xy, "origin": prior[0]}


def seguimiento(t, x):
    seg = retirada(t, x)
    if seg is None:
        return None, "sin retirada"
    stop = seg["start"] + CLOSE[-1]
    if t[-1] < stop or np.max(np.diff(t[t < stop])) > 0.085:
        return None, "reloj incompleto"
    ids = calendario(t, seg)
    if ids is None:
        return None, "calendario"
    y = x[ids]
    z, _q = atlas80.run(tracker(), y[None])
    z = z[0]
    vis = z[:, :, :, 2].mean(axis=(0, 2))
    if (vis[:4] > 0.55).sum() < 3 or (vis[6:12] < 0.55).sum() < 2:
        return None, "reposo o compresión"
    # El primer anclaje queda fijado en el primer cierre. Se interrumpe
    # la trayectoria si se pierde el tejido en tres observaciones sucesivas.
    if vis[14] < 0.35:
        return None, "tejido no visible al inicio"
    xy = coordenadas(y, z)
    if not valida(xy, vis):
        return None, "geometría perdida"
    return (seg, xy, y, z, vis), "ok"


def valida(p, vis):
    a = p["xy"][14:]
    inside = (a[:, :, 0] > 1) & (a[:, :, 0] < 46) & (a[:, :, 1] > 1) & (a[:, :, 1] < 78)
    good = (inside.sum(1) >= 10) & (vis[14:] > 0.45)
    bad = 0
    for ok in good:
        bad = 0 if ok else bad + 1
        if bad >= 3:
            return False
    return bool(good[0] and np.isfinite(a).all())


def obtener(path):
    """Devuelve el atlas de 39×150×4 y la salida estimada, o dos nulos."""
    try:
        path = Path(path)
        t, x = atlas80.decode(path)
        state, _ = seguimiento(t, x)
        if state is None:
            return None, None
        seg, p, *_ = state
        raw = atlas80.extract(path, seg, p)
        return raw, seg["start"]
    except (ValueError, cv.error):
        return None, None
