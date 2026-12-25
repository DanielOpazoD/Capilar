"""Muestreo más amplio con el anclaje de 544. Solo entradas de cámara."""

from unittest.mock import patch
import cv2 as cv
import numpy as np
import zonas542 as original
from malla535 import OFF, GRID, LENGTH, mesh
from sensor534 import W, H
from trayecto540 import trajectory

UV = np.array([(x, y) for y in range(-6, 7) for x in range(-6, 7)], "f") * 0.14
IX = np.arange(169).reshape(13, 13)
C25 = IX[2:11:2, 2:11:2].ravel()
A25 = IX[::3, ::3].ravel()
C81 = IX[2:11, 2:11].ravel()
A169 = IX.ravel()
assert np.allclose(UV[C25], GRID[:25])


def contact(frames, t, i, j, centers, r):
    # Geometría, textura, cambio de oclusión y señales hasta el anclaje. No se usa el T90.
    def take(z):
        return cv.remap(
            z,
            centers.astype("f")[:, None, :],
            None,
            cv.INTER_LINEAR,
            borderMode=cv.BORDER_REPLICATE,
        ).reshape(len(UV), -1)

    def stamp(a):
        return int(np.argmin(abs(t - t[i] - a)))

    im = frames[j].astype("f")
    b, g, red = cv.blur(im, (3, 3)).transpose(2, 0, 1)
    skin = (
        (red > g * 1.045) & (red > b * 1.05) & (red > 42) & (g - b < 0.36 * red)
    ).astype("uint8")
    edge = cv.distanceTransform(
        cv.morphologyEx(skin, cv.MORPH_CLOSE, np.ones((3, 3), "uint8")), cv.DIST_L2, 5
    )
    y = cv.cvtColor(im, cv.COLOR_BGR2GRAY)
    tex = cv.blur(abs(y - cv.blur(y, (7, 7))), (5, 5))
    diffs = [
        cv.blur(abs(im - frames[stamp(dt)]).mean(2), (5, 5))
        for dt in [-0.17, 0, 0.1, 0.2, 0.34]
    ]
    signal = np.stack([edge / r, tex, red - g, g - b, y, *diffs], -1)
    # OpenCV compila algunas rutas de remuestreo solo para <=4 canales.
    photo = np.hstack([take(z) for z in signal.transpose(2, 0, 1)])
    local = photo - photo[84]
    return np.column_stack(
        [UV, abs(UV), np.linalg.norm(UV, axis=1), np.full(len(UV), r), photo, local]
    ).astype("f")


def extract(native, frames, t, manual=None):
    _, i, j, _ = trajectory(frames, t)
    disps = []

    def both(ref, new, points, weights, r):
        if not disps:
            centers = UV * r + anchor[0]
            extra = np.exp(
                -np.square((centers[:, None] - points[None]) / r).sum(2) / 0.43
            )
            extras.append(extra)
        delta, stats = mesh(ref, new, points, np.vstack([weights, extras[0]]), r)
        # El caso sin puntos fiables de 535 devuelve únicamente los 33 ceros originales.
        if len(delta) == len(weights):
            assert not np.any(delta) and stats[0] == 0
            disps.append(np.zeros_like(UV))
            return delta, stats
        disps.append(delta[len(weights) :])
        return delta[: len(weights)], stats

    anchor = []
    extras = []

    def center(views):
        loc = localizer(views) if manual is None else (*manual, 0.0, 1.0)
        anchor.append(np.asarray(loc[:2], "f"))
        return loc

    localizer = original.locate
    with patch.object(original, "mesh", both), patch.object(original, "locate", center):
        x, info, _ = original.sample(native, frames, t)
    r = info["rad"] * W
    centers = anchor[0] + UV * r
    desc = contact(frames, t, i, j, centers, r)
    pos = np.zeros((LENGTH, len(UV), 2), "f")
    raw = np.zeros((LENGTH, len(UV), 4), "f")
    scale = np.array([native[0].shape[1] / W, native[0].shape[0] / H], "f")
    count = 0
    for k in range(i + 1, len(t)):
        n = round((t[k] - t[i]) * 30) - 7
        if n < 0:
            continue
        if n >= LENGTH:
            break
        pos[n] = centers + disps[count]
        count += 1
        xy = ((pos[n, :, None] + OFF * r + 0.5) * scale - 0.5).astype("f")
        pixels = cv.remap(
            native[k], xy, None, cv.INTER_LINEAR, borderMode=cv.BORDER_REPLICATE
        ).astype("f")
        usable = (
            (pixels.max(2) < 250)
            & (pixels.min(2) > 9)
            & (xy[:, :, 0] > 0)
            & (xy[:, :, 0] < native[k].shape[1] - 1)
            & (xy[:, :, 1] > 0)
            & (xy[:, :, 1] < native[k].shape[0] - 1)
        )
        raw[n, :, :3] = pixels.mean(1)
        raw[n, :, 3] = usable.mean(1)
    assert count == len(disps)
    # Control exacto de los centros, tamaños y pesos de la ruta anterior.
    assert np.max(abs(raw[:, C25, :3].reshape(LENGTH, -1) - x[:, :75])) < 0.08
    return x, info, raw, desc, pos
