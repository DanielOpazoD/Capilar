"""Ventana cerrada. Ni duración programada ni señal del simulador llegan al lector."""

import cv2 as cv
import numpy as np

cv.setNumThreads(1)
W, H = 108, 192


def read(path, lo=0, hi=None):
    v = cv.VideoCapture(str(path), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
    frames = []
    ts = []
    try:
        if not v.isOpened():
            raise ValueError("Video ilegible")
        if lo and not v.set(cv.CAP_PROP_POS_FRAMES, lo):
            raise ValueError("Recorte")
        while hi is None or len(ts) < hi - lo + 1:
            ok, f = v.read()
            if not ok:
                break
            ts.append(v.get(cv.CAP_PROP_POS_MSEC) * 0.001)
            frames.append(cv.resize(f, (W, H), interpolation=cv.INTER_AREA))
            if len(ts) > 600:
                raise ValueError("Fuera de la ruta corta")
    finally:
        v.release()
    if len(ts) < 22 or np.min(np.diff(ts)) <= 0:
        raise ValueError("Marcas temporales inválidas")
    return np.asarray(frames), np.asarray(ts) - ts[0]


def release(f, t):
    # Contraste espacial en cada canal para desestimar variaciones globales.
    a = np.stack(
        [cv.resize(x[15:108], (36, 31), interpolation=cv.INTER_AREA) for x in f]
    ).astype("f")
    a -= a.mean((1, 2), keepdims=True)
    d = np.abs(np.diff(a, axis=0)).mean(3)
    power = np.partition(d.reshape(len(d), -1), -120)[:, -120:].mean(1)
    k = np.argmax(power)
    bg = np.median(power)
    th = bg + max(1.4, 0.095 * (power[k] - bg))
    i = k
    while (
        i > 0
        and t[k] - t[i] < 0.32
        and (power[i - 1] > th or (i >= 2 and power[i - 2] > th))
    ):
        i -= 1
    return int(i), float(power[k] / max(bg, 1)), power


def locate(f, t, i):
    j = min(len(f) - 1, np.searchsorted(t, t[i] + 0.55))
    b, g, r = cv.blur(f[j], (3, 3)).astype("f").transpose(2, 0, 1)
    skin = ((r > g * 1.04) & (r > b * 1.025) & (r > 41) & (g - b < 0.36 * r)).astype(
        "uint8"
    )
    dist = cv.distanceTransform(
        cv.morphologyEx(skin, cv.MORPH_CLOSE, np.ones((3, 3), "uint8")), cv.DIST_L2, 5
    )
    # El borde de entrada del operador indica desde qué lado buscar su extremo.
    motion = (
        np.abs(np.diff(f[i : j + 1 : 2].astype("f"), axis=0)).mean(3).sum(0)
        if j >= i + 2
        else np.zeros_like(r)
    )
    motion = cv.blur(motion, (7, 7))
    motion[:17] = 0
    motion[100:] = 0
    profile = motion.max(0)
    left = profile[:12].mean() > profile[-12:].mean()
    target = np.where(profile > np.percentile(profile, 85) * 0.59)[0]
    end = (target[-1] if left else target[0]) if len(target) else W / 2
    # Preferir radios interiores cerca de la punta, a una distancia del extremo de un radio.
    y, x = np.indices(r.shape)
    rad = np.clip(dist, 6, 22)
    score = (
        np.minimum(dist, 26)
        + 0.055 * cv.blur(motion, (11, 11))
        - 0.33 * np.abs(x - end + (1 if left else -1) * rad)
        - 0.39 * y
    )
    score += 0.6 * cv.blur(skin.astype("f"), (9, 9)) * np.roll(dist, -12, axis=0)
    score[(y < 23) | (y > 89) | (x < 9) | (x > W - 10)] = -1e5
    v, u = np.unravel_index(np.argmax(score), score.shape)
    return (
        int(j),
        int(u),
        int(v),
        float(np.clip(dist[v, u], 6, 21)),
        bool(left),
        int(end),
    )
