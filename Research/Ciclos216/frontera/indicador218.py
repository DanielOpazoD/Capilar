"""Puntuar retención cromática de una película usando solo cuadros y cadencia."""

from collections import deque

import cv2 as cv
import numpy as np

LAGS = (1, 2, 4)
BLOCK = 16
HZ = 8
SAMPLES = 8 * HZ + 1


def count(mask):
    # Cada celda contiene un macrobloque completo de 16 × 16 píxeles.
    z = cv.integral(mask.astype(np.uint8))[::BLOCK, ::BLOCK]
    return (z[1:, 1:] - z[1:, :-1]) - (z[:-1, 1:] - z[:-1, :-1])


def project(bgr):
    if bgr.ndim != 3 or bgr.shape[2] != 3 or bgr.dtype != np.uint8:
        raise ValueError("Se requieren fotogramas BGR de 8 bits")
    b, g, r = cv.split(bgr)
    warm = (r > g) & (r > b) & (r < 255) & (b > 0)
    ycc = cv.cvtColor(bgr, cv.COLOR_BGR2YCrCb)
    return warm, np.ascontiguousarray(ycc[:, :, 1:])


def compare(a, b):
    eligible = a[0] & b[0]
    active = count(eligible) >= 128
    delta = cv.absdiff(a[1], b[1])
    changed = (delta[:, :, 0] >= 2) | (delta[:, :, 1] >= 2)
    still = count(eligible & changed) < 16
    return int(np.count_nonzero(active & still)), int(np.count_nonzero(active))


def abstain(reason):
    return {"score": None, "alert": None, "reason": reason}


def evaluar(frames, fps):
    """Recibe únicamente imágenes consecutivas. Se asume cadencia constante."""
    if not np.isfinite(fps) or fps < HZ:
        return abstain("cadencia")
    recent = deque(maxlen=max(LAGS))
    observations = {lag: deque(maxlen=SAMPLES - lag) for lag in LAGS}
    j = 0
    for i, frame in enumerate(frames):
        if i != int(j * fps / HZ + 0.5):
            continue
        current = project(frame)
        for lag in LAGS:
            if len(recent) >= lag:
                observations[lag].append(compare(recent[-lag], current))
        recent.append(current)
        j += 1
    if j < SAMPLES:
        return abstain("duración")
    counts = [np.sum(observations[lag], axis=0).tolist() for lag in LAGS]
    if any(not n for _, n in counts):
        return abstain("sin bloques")
    score = sum(a / b for a, b in counts) / len(counts)
    return {"score": score, "alert": score >= 0.5, "counts": counts}


def pelicula(path):
    """El adaptador solo proporciona la cadencia y los píxeles decodificados."""
    cap = cv.VideoCapture(str(path), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
    if not cap.isOpened():
        raise ValueError("MP4 ilegible")

    def frames():
        while True:
            ok, bgr = cap.read()
            if not ok:
                break
            yield bgr

    try:
        return evaluar(frames(), cap.get(cv.CAP_PROP_FPS))
    finally:
        cap.release()
