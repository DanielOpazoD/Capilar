"""Prueba de sensibilidad sin cambiar la posición central conocida."""

import sys
import numpy as np
import cv2 as cv
from escenas import D, W, H, scenario, START, AXIS, TYPES
from reciente import Recent

Y, X = np.mgrid[:H, :W].astype("f")


def distorted(image, pos, i, seed, rng):
    t = i / 12
    # Alrededor del centro la escala vertical se relaja de forma diferente a la horizontal.
    u = X - float(pos[0])
    v = Y - float(pos[1])
    r = np.exp(-(u * u + v * v) / (0.85 * D) ** 2)
    amplitude = (0.07 + 0.04 * (seed % 4)) * (1 - np.exp(-t / 1.8))
    x = X + r * (amplitude * u + 0.08 * np.sin(1.5 * t) * v)
    y = Y - r * amplitude * 0.45 * v
    f = cv.remap(
        image,
        x.astype("f"),
        y.astype("f"),
        cv.INTER_LINEAR,
        borderMode=cv.BORDER_REPLICATE,
    )
    sigma = 0.45 + 0.38 * np.sin(2 * t + seed)
    f = cv.GaussianBlur(f, (5, 5), sigma).astype("f") + rng.normal(0, 1.1, f.shape)
    return np.rint(f).clip(0, 255).astype("u1")


def run(seed, name):
    data = []
    rng = np.random.default_rng(seed)
    for i, (image, pos, cover) in enumerate(scenario(seed, name)):
        gray = distorted(image, pos, i, seed, rng)
        if not i:
            model = Recent(gray, START, AXIS)
        a, b = model.locate(gray, i / 12)

        def error(x):
            return np.nan if x is None else np.linalg.norm(x - pos) / D

        data.append([cover, error(a), error(b)])
    return data


if __name__ == "__main__":
    rows = []
    for seed in range(267401, 267417):
        rows.append([run(seed, name) for name in TYPES])
        print(seed, flush=True)
    np.save(sys.argv[1], rows)
