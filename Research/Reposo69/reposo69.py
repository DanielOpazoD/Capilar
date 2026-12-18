"""Localización del ciclo por dos cambios espaciales. Entrada de video sin metadatos del simulador."""

import cv2 as cv
import numpy as np
from muestras68 import colors
from registro67 import register
from trayectoria67 import onset

GRID = np.arange(-12, 40) / 4  # Aproximar solo la historia de oclusión del rastreador a 4 Hz.
END = 9.9


def decode(path):
    stream = cv.VideoCapture(str(path))
    stream.set(cv.CAP_PROP_BUFFERSIZE, 2)
    t = []
    x = []
    try:
        while stream.isOpened():
            ok, img = stream.read()
            if not ok:
                break
            stamp = stream.get(cv.CAP_PROP_POS_MSEC) / 1000
            if not t:
                base = stamp
            stamp -= base
            if not np.isfinite(stamp) or t and stamp <= t[-1]:
                raise ValueError("Reloj de video no creciente.")
            if stamp >= 40:
                break
            if abs(img.shape[1] / img.shape[0] - 9 / 16) > 0.04:
                raise ValueError("Se necesita un video vertical 9∶16.")
            if t and stamp - t[-1] < 0.030:
                continue
            x.append(cv.resize(img, (48, 80), interpolation=cv.INTER_AREA))
            t.append(stamp)
    finally:
        stream.release()
    if len(x) < 8:
        raise ValueError("Video demasiado breve.")
    return np.array(t), np.stack(x)


def at(t, v):
    j = np.searchsorted(t, v).clip(1, len(t) - 1)
    return j - (np.abs(t[j - 1] - v) <= np.abs(t[j] - v) + 1e-7)


def energy(delta):
    # Eliminar el brillo medio y limitar el peso de regiones pequeñas muy brillantes.
    delta = delta - delta.mean((1, 2), keepdims=True)
    return np.sqrt(np.minimum(delta**2, 110**2).mean((1, 2, 3)))


def first_two(distance, threshold, after):
    mask = distance > threshold
    matches = np.flatnonzero(mask[:-1] & mask[1:] & after[:-1])
    return int(matches[0]) if len(matches) else None


def segment(t, x):
    if t[-1] < 2.25:
        return "breve"
    k = at(t, np.arange(0, min(30.1, t[-1]), 0.10))
    u = t[k]
    y = x[k].astype("f")
    resting = np.median(y[:5], axis=0)
    drift = energy(y - resting)
    cut = max(4.0, float(np.max(drift[:5])) * 2.8)
    i = first_two(drift, cut, u >= 0.5)
    if i is None or u[i] < 0.73 or u[i] + 1.3 > t[-1]:
        return "sin entrada estable"
    before = u[i] - 0.49
    if before < 0.43:
        return "reposo demasiado corto"
    mid = (u >= u[i] + 0.50) & (u <= u[i] + 0.97)
    hold = np.median(y[mid], axis=0)
    contrast = float(energy((hold - resting)[None])[0])
    if contrast < max(6.0, 1.45 * cut):
        return "contacto ambiguo"
    gap = energy(y - hold)
    a = max(3.0, 0.125 * contrast, 2.3 * float(np.max(gap[mid])))
    # La iluminación puede derivar durante una presión larga. Exigir movimiento local simultáneo.
    step = np.r_[0.0, energy(y[1:] - y[:-1])]
    j = first_two(gap, a, (u > u[i] + 1.02) & (step > max(3.0, 0.14 * contrast)))
    if j is None or j + 4 >= len(u):
        return "sin retirada"
    # Buscar el primer movimiento nativo que se sostiene. No esperar a descubrir tejido blanco.
    win = np.flatnonzero((t >= u[j] - 0.46) & (t <= u[j] + 0.21))
    last = np.median(y[(u >= u[j] - 0.72) & (u <= u[j] - 0.32)], axis=0)
    e = energy(x[win].astype("f") - last)
    p = first_two(e, max(2.7, 0.085 * contrast), np.ones(len(e), bool))
    if p is None:
        return "retirada dudosa"
    start = t[max(0, win[p] - 1)]
    if start - u[i] < 1.08 or start + END > t[-1] + 1e-6:
        return "observación corta"
    if np.max(np.diff(t[t <= start + END])) > 0.085:
        return "cuadros ausentes"
    # 4 muestras basales visibles. Solo al rastreador se le acorta el intervalo inmóvil cubierto.
    chosen = GRID + start
    chosen[:4] = np.linspace(0.0, before, 4)
    chosen[4:6] = u[i] + np.array([0.02, 0.24])
    chosen[6:12] = np.linspace(min(u[i] + 0.54, start - 0.35), start - 0.25, 6)
    inds = at(t, chosen)
    if np.min(np.diff(inds)) <= 0:
        return "contacto corto"
    return dict(
        start=float(start),
        before=float(before),
        stop=float(start + END),
        ids=inds,
        contrast=contrast,
        enter=float(u[i]),
        precount=int((t <= before).sum()),
    )


def dense(t, x, xy, center, hz):
    # Ventanas iguales en segundos. Ninguna muestra de la cola supera el plazo.
    a = at(t, np.arange(center + 0.5, center + 9.87, 1 / hz))
    a = np.unique(a[(t[a] <= center + END + 1e-8) & (t[a] >= center + 0.46)])
    if not len(a):
        raise ValueError("Sin tiempo suficiente.")
    times = t[a] - center
    v = (times * 4 + 12).clip(14, len(GRID) - 1)
    left = v.astype(int)
    w = (v - left)[:, None, None]
    pos = (1.0 - w) * xy[left] + w * xy[np.minimum(left + 1, len(GRID) - 1)]
    pix = colors(x[a], pos)
    out = []
    for ref in GRID[14:]:
        use = (times >= ref - 0.125 - 1.0e-7) & (times < ref + 0.125 - 1.0e-7)
        out.append(np.mean(pix[use], axis=0) if use.any() else pix[np.argmin(abs(times - ref))])
    return np.stack(out)


def points(t, x, seg, z, q, *, hz=30, touch=None, old=False):
    y = x[seg["ids"]]
    onset67, j = onset(q, z, GRID)
    if j is None or abs(onset67) > 0.34:
        return "retirada discordante"
    xy, support = register(y, z, q, GRID)
    visible = z[:, :, :, 2].mean(0)
    m = int(np.searchsorted(GRID, onset67 + 0.5))
    prior = np.median(z[:, m : m + 2, :, 5:7], axis=(0, 1))
    if touch is not None:
        shift = np.asarray(touch) - prior[0]
        if np.linalg.norm(shift) > 6:
            return "centro incompatible"
        prior += shift
        xy += shift
    xy[:4] = prior
    center = seg["start"]
    base = np.flatnonzero(t <= seg["before"])
    # El criterio precontacto se aplica a cada muestra. Se descarta la serie si no hay tejido reconocible.
    if (visible[:4].mean(1) > 0.55).sum() < 3 or len(base) < 6:
        return "reposo oculto"
    if (visible[6:12].mean(1) < 0.55).sum() < 2:
        return "sin oclusión"
    if (visible[15:].mean(1) > 0.55).mean() < 0.90:
        return "tejido perdido"
    legacy = at(t, np.arange(0, min(center - 2.15, 16), 0.25))
    if old:
        if len(legacy) < 3:
            return "referencia antigua ausente"
        base = legacy
    pix = colors(y, xy)
    baseline = colors(x[base], np.broadcast_to(prior, (len(base), 13, 2)))
    rest = np.median(baseline, axis=0)
    pix[14:] = dense(t, x, xy, center, hz)
    stable = float(np.median(np.abs(baseline[:, :13] - rest[:13])))
    return dict(
        pix=pix,
        rest=rest,
        vis=visible[14:],
        stable=stable,
        origin=prior[0],
        support=float(np.median(support[15:])),
        delta=float(onset67),
        xy=xy,
    )
