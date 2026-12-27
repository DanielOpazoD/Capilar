"""Vídeo vertical a tamaño nativo. El movimiento se estima en una copia pequeña."""

import cv2 as cv
import numpy as np
from optica528 import W, H, release, locate

cv.setNumThreads(1)


def read(path, lo=0, hi=None):
    v = cv.VideoCapture(str(path), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
    ts = []
    native = []
    small = []
    try:
        if not v.isOpened():
            raise ValueError("Video ilegible")
        if lo and not v.set(cv.CAP_PROP_POS_FRAMES, lo):
            raise ValueError("Recorte")
        while hi is None or len(ts) <= hi - lo:
            ok, a = v.read()
            if not ok:
                break
            stamp = v.get(cv.CAP_PROP_POS_MSEC) * 0.001
            if ts and stamp - ts[0] > 7.4:
                break
            if ts and stamp - ts[-1] < 0.025:
                continue
            if abs(a.shape[1] / a.shape[0] - W / H) > 0.04:
                raise ValueError("Formato vertical requerido")
            ts.append(stamp)
            native.append(a)
            small.append(cv.resize(a, (W, H), interpolation=cv.INTER_AREA))
    finally:
        v.release()
    if len(ts) < 22 or np.max(np.diff(ts)) > 0.085:
        raise ValueError("Tiempo insuficiente o discontinuo")
    return native, np.stack(small), np.array(ts) - ts[0]


def anchor(f, t):
    # Las maniobras comienzan durante la presión. Un mismo prefijo sirve para todas las duraciones.
    n = np.searchsorted(t, 2.12)
    i, q, _ = release(f[:n], t[:n])
    j, x, y, r, left, end = locate(f, t, i)
    # El contorno superior ayuda a no desplazar el centro hacia la mitad de la falange.
    b, g, red = cv.blur(f[j], (3, 3)).astype("f").transpose(2, 0, 1)
    skin = (red > g * 1.045) & (red > b * 1.05) & (red > 42) & (g - b < 0.36 * red)
    mask = cv.morphologyEx(
        skin.astype("uint8"), cv.MORPH_CLOSE, np.ones((3, 3), "uint8")
    )
    dist = cv.distanceTransform(mask, cv.DIST_L2, 5)
    # Tomar el primer componente continuo que incluye el cuerpo del dedo.
    z = np.arange(H)[:, None]
    body = mask.copy()
    body[red - g < 12] = 0
    body[:14] = 0
    top = (
        np.max(np.where((body == 0) & (z <= np.clip(y + 8, 40, 90)), z, 0), axis=0) + 1
    )
    xx = np.arange(W)
    radius = np.clip(dist[np.minimum(top + 20, H - 1), xx], 7, 21)
    yc = np.clip(top + np.round(radius * 0.92).astype(int), 20, 93)
    score = np.minimum(dist[yc, xx], 21) - 0.45 * abs(xx - x) - 0.23 * abs(yc - y)
    u = int(np.argmax(score))
    if score[u] > 4 and abs(u - x) < r * 0.85 and 17 <= top[u] < 75:
        y = int(yc[u])
        x = u
        r = float(radius[u])
    return i, j, x, y, r, q
