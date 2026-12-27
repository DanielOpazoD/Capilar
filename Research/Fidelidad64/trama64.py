"""Grano de albedo fijado a coordenadas del tejido. Sin copiar huellas personales."""

import cv2 as cv
import numpy as np


def weave(x, y, seed, j):
    rng = np.random.default_rng([64301, seed, j])
    p = rng.uniform(0, 2 * np.pi, 3)
    x0 = rng.uniform(-3.0, 3.0)
    y0 = rng.uniform(-2.0, 3.0)
    scale = rng.uniform(0.68, 1.27)

    def field(dx, dy):
        noise = rng.standard_normal((224, 96), dtype=np.float32)
        xx = 45 + x / dx
        yy = 59 + y / dy
        q = cv.remap(
            noise,
            xx[:, None].astype("f"),
            yy[:, None].astype("f"),
            cv.INTER_CUBIC,
            borderMode=cv.BORDER_REFLECT_101,
        )
        return q[:, 0]

    # Bandas en la dirección longitudinal y variaciones más finas en ambas direcciones.
    cloud = field(1.8, 0.85)
    small = field(0.57, 0.42)
    curve = np.hypot(x - x0, (y - y0) * rng.uniform(0.57, 0.93))
    fine = np.sin(rng.uniform(11.0, 16.0) * curve + p[0] + 0.57 * cloud + 0.39 * np.sin(x + p[2]))
    shade = 0.045 * cloud + 0.072 * small + 0.026 * fine
    return 1.0 + np.clip(scale * shade, -0.24, 0.24)
