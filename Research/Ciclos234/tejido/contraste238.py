"""Exploración posterior. ¿Desaparece el brillo a costa de borrar señal útil?"""

import sys
from pathlib import Path

import cv2 as cv
import numpy as np
from fuentes230 import ANCHORS, CENTER, GRID, RADIUS, clips
from seguir230 import basis

from registro238 import Register, linear, observe, ratios


def locked(reader, frame, points):
    """Mismo núcleo y corrección especular de 238, sin descontar testigo."""
    p = reader.pinv @ (points - reader.base.targets)
    xy = reader.center + reader.r * reader.inner + basis(reader.inner) @ p
    observed = observe(linear(frame), xy)
    v = ratios(reader.refinner, observed)
    blue = v[:, 0]
    usable = observed.max(axis=1) < 0.983
    if usable.sum() < 10:
        usable = np.ones(len(blue), bool)
    low = usable & (blue < np.quantile(blue[usable], 0.22) + 0.013)
    return np.median(v[low, 1] - 0.70 * np.maximum(v[low, 0] - 0.010, 0))


def far_reference(ref):
    reader = Register(ref, ANCHORS)
    # Contraste exploratorio posterior al hallazgo del testigo contaminado.
    # Mantener la misma distribución de puntos a 2,4 radios adicionales.
    reader.outer[:, 1] += 2.4
    reader.refouter = observe(reader.rest, reader.center + reader.r * reader.outer)
    return reader


def probe(frames):
    # Perturbación de cámara fija para medir la sensibilidad al tamaño de
    # la huella. No se presupone que sea el centro real de presión.
    frames = np.stack(
        [cv.resize(f, (96, 144), interpolation=cv.INTER_AREA) for f in frames]
    )
    reader = Register(frames[0], ANCHORS)
    remote = far_reference(frames[0])
    radius = np.linalg.norm(GRID - CENTER, axis=2) / RADIUS
    areas = [
        np.zeros_like(radius),
        np.clip((1.48 - radius) / 0.46, 0, 1),
        np.clip((3.8 - radius) / 0.9, 0, 1),
        np.ones_like(radius),
        np.ones_like(radius),
    ]
    rows = np.full((6, 2, 5, 4), np.nan)
    for k, frame in enumerate(frames[1:]):
        x, y = GRID.transpose(2, 0, 1)
        spot = 0.22 * np.exp(-(((x - 37 - 4 * k) / 10) ** 2) - ((y - 43) / 8) ** 2)
        spec = spot[..., None] * [0.89, 1, 1.07]
        for j, glare in enumerate([0, spec]):
            for i, mask in enumerate(areas):
                change = mask[..., None] * [0.008, 0.04, 0.0]
                source = (frame / 255) ** 2.2 * np.exp(change)
                # El último caso deriva en cámara después de integrar el reflejo.
                if i == 4:
                    source = ((frame / 255) ** 2.2 + glare) * np.exp(change)
                else:
                    source = source + glare
                observed = np.clip(source, 0, 1)
                image = np.rint(255 * observed ** (1 / 2.2)).astype("u1")
                if i == 3:
                    uniform = image
                if i == 4 and j == 0:
                    np.testing.assert_array_equal(image, uniform)
                points, valid = reader.track(image)
                color = reader.color(image, points, valid)
                if color is not None:
                    rows[k, j, i] = [
                        *color,
                        remote.color(image, points, valid)[1],
                        locked(reader, image, points),
                    ]
    return rows[:, :, 1:] - rows[:, :, :1]


if __name__ == "__main__":
    np.savez_compressed(Path(sys.argv[1]), delta=np.stack([probe(f) for f in clips()]))
