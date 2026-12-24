"""Diagnóstico de compresión de una toma a partir de luminancia decodificada."""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PAIR_STARTS = (0, 7, 22, 44, 66)
FEATURES = (
    "block4",
    "block8",
    "block16",
    "flat",
    "rough",
    "still",
    "heldTiles",
    "change",
)
# Mantiene la escala nativa de los bordes. El modelo solo se ajusta y evalúa en 8 bits.


def read(path):
    import cv2 as cv

    movie = cv.VideoCapture(str(path), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
    keep = {i + j for i in PAIR_STARTS for j in (0, 1)}
    frames = []
    try:
        for i in range(max(keep) + 1):
            if not movie.grab():
                return None
            if i in keep:
                ok, image = movie.retrieve()
                if not ok or image is None or image.dtype != np.uint8:
                    return None
                h, w = image.shape[:2]
                if min(h, w) < 64:
                    return None
                # Recorte en múltiplos de 16 para preservar la rejilla de bloques.
                y, x = max(0, (h - 384) // 32 * 16), max(0, (w - 384) // 32 * 16)
                image = image[
                    y : y + min(384, h // 16 * 16), x : x + min(384, w // 16 * 16)
                ]
                frames.append(cv.cvtColor(image, cv.COLOR_BGR2GRAY))
    finally:
        movie.release()
    if any(f.shape != frames[0].shape for f in frames):
        return None
    return np.stack(frames)


def features(seq):
    if seq is None:
        return None
    if seq.dtype != np.uint8 or seq.ndim != 3 or len(seq) != 2 * len(PAIR_STARTS):
        raise ValueError("Se esperan cinco pares de luminancia entera de ocho bits")
    y = seq.astype(np.int16)
    n, h, w = y.shape
    if min(h, w) < 64 or h % 16 or w % 16:
        raise ValueError(
            "Los dos lados deben ser múltiplos de 16 de al menos 64 píxeles"
        )
    if (y.max((1, 2)) - y.min((1, 2))).max() < 8:
        return None
    diff = abs(y[1::2] - y[::2])
    if not diff.any() and np.all(y == y[0]):
        return None
    # Usar saltos de baja amplitud limita la influencia de los bordes anatómicos.
    grid = []
    flat = []
    rough = []
    for a in (y, y.transpose(0, 2, 1)):
        d = np.diff(a, axis=2)
        small = np.minimum(abs(d), 8)
        mean = small.mean((0, 1))
        coords = np.arange(1, len(mean) + 1)
        grid.append(
            [
                np.log(
                    (0.02 + mean[coords % k == 0].mean())
                    / (0.02 + mean[coords % k != 0].mean())
                )
                for k in (4, 8, 16)
            ]
        )
        flat.append((d == 0).mean())
        rough.append(np.minimum(abs(np.diff(d, axis=2)), 8).mean())
    changes = diff.reshape(n // 2, h // 8, 8, w // 8, 8).sum((2, 4))
    values = [
        *np.mean(grid, 0),
        np.mean(flat),
        np.log1p(np.mean(rough)),
        (diff == 0).mean(),
        (changes == 0).mean(),
        np.log1p(np.minimum(diff, 8).mean()),
    ]
    return dict(zip(FEATURES, map(float, values), strict=True))


@lru_cache
def model():
    return json.loads((HERE / "Pesos451.json").read_text())


def score(values, weights):
    a = np.asarray([values[k] for k in FEATURES], float)
    if not np.isfinite(a).all() or tuple(weights["features"]) != FEATURES:
        raise ValueError("Perfil o pesos incompatibles")
    z = (a - weights["center"]) / weights["scale"]
    margin = z @ weights["coef"] + weights["offset"]
    return float(1 / (1 + np.exp(-np.clip(margin, -30, 30))))


def predict(path):
    v = features(read(path))
    if v is None:
        return {
            "score": None,
            "high": None,
            "reason": "secuencia insuficiente o sin variación",
            "features": None,
        }
    s = score(v, model())
    return {
        "score": s,
        "high": s >= 0.5,
        "reason": "índice experimental de compresión",
        "features": v,
    }
