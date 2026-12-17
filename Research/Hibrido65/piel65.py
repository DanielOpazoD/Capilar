"""Anatomía de 65. Rayos de cámara → coordenadas del material → albedo y desplazamientos en mm."""

from functools import lru_cache
from unittest.mock import patch

import centro50
import cv2 as cv
import escena
import numpy as np
from banco63 import design
from fisica import lighting, unit
from pliegues64 import params
from pliegues64 import scene as old_scene

from datos65 import ROOT

ARMS = ("base64", "forma", "piel", "movil")


@lru_cache(None)
def bundle(rep, pilot):
    p = ROOT / f"piloto{rep}.npz" if pilot else ROOT / "gpu" / f"atlas{rep}.npz"
    with np.load(p, allow_pickle=False) as z:
        return {k: z[k].astype("f") for k in ("shape", "albedo", "relief", "modes", "tau", "det")}


def sample(a, xy):
    if len(xy) >= 30000:
        return np.concatenate([sample(a, xy[i : i + 29000]) for i in range(0, len(xy), 29000)])
    d = a.shape[1]
    v = np.asarray(xy, "f").reshape(-1, 1, 2) * d - 0.5
    return cv.remap(
        np.asarray(a, dtype=np.float32), v, None, cv.INTER_LINEAR, borderMode=cv.BORDER_REFLECT_101
    ).reshape(len(xy), -1)


def plate(stage, seed, arm, pilot, custom=None):
    assert arm in ARMS
    if custom is None:
        j0 = seed - (2100001 if pilot else 2101001)
        assert 0 <= j0 < (4 if pilot else 108)
        rep = j0 % 3
        n0 = (j0 // 3) * 3 + (0 if pilot else 12)
        library = bundle(rep, pilot)
    else:
        rep, library = custom
        n0 = 0
    record = []
    original = centro50.original
    native = escena.intersect

    def paint(d, center, rot, pigment, sat, delta):
        j = len(record)
        i = n0 + j
        cap, fold, _ = library["shape"][i].astype(float)
        length = 10.0 if arm == "base64" else cap * 16.0

        def ray(d, c, r):
            return native(d, c, r, (8.0, length, 6.6))

        with patch.object(escena, "intersect", ray):
            dep, p, normal, color, flash, w = original(d, center, rot, pigment, sat, delta)
        active = np.isfinite(dep)
        x, y, _ = p[active].T
        uv = np.column_stack((x / 16.0 + 0.5, (y + length) / 16.0)).astype("f")
        if arm in ("base64", "forma"):
            pos, _, _, _, _, phase, *_ = params(seed, j)
            mid = pos + 0.1 * np.sin(phase)
        else:
            mid = fold * 16.0 - length
            # Se integra la textura en cada rayo antes de oclusión, exposición y compresión.
            mat = library["albedo"][i]
            relief = library["relief"][i]
            # Prefiltro aproximado con la huella de un píxel en el atlas.
            pix = max(18.0, 16.0 * 3 * d.shape[1] / center[2])
            sigma = 0.33 * mat.shape[1] / pix
            mat = cv.GaussianBlur(mat, (0, 0), sigma)
            dz, dx = np.gradient(cv.GaussianBlur(relief, (0, 0), max(0.8, sigma)) * mat.shape[1])
            old, sh, _ = lighting(normal[active], -unit(d[active]), escena.LIGHT)
            grad = sample(np.stack((dx, dz), -1), uv)
            slopes = np.column_stack((grad, np.zeros(len(grad))))
            n = unit(normal[active] + 0.45 * (slopes @ rot.T))
            diffuse, _, _ = lighting(n, -unit(d[active]), escena.LIGHT)
            ridge = np.sin(13 * np.hypot(x + 0.7, 0.72 * (y - 1)) + 0.6 * np.sin(x))
            groove = 0.19 * sum(
                np.exp(-(((y - k - 0.04 * x * x) / 0.22) ** 2)) for k in (14.0, 15.2, 31.0)
            )
            ratio = sample(mat, uv)[:, 0] * diffuse / (old * (0.99 + 0.022 * ridge - groove))
            specular = 0.052 * sh[:, None]
            color[0] = specular + (color[0] - specular) * ratio[:, None]
            color[1:] *= ratio[None, :, None]
        atlas = np.zeros((*dep.shape, 2), "f")
        atlas[active] = uv
        record.append((np.asarray(center), rot, mid, length, atlas, i))
        return dep, p, normal, color, flash, w

    with patch.object(centro50, "original", paint):
        if arm in ("base64", "forma"):
            cfg, h = old_scene(stage, seed, "textura")
        else:
            cfg, h = design(stage, seed)
    assert len(record) == h.n
    center, rot, mid, length, atlas, i = record[h.target]

    def project(v):
        a = center + rot @ np.asarray(v)
        return (a[:2] * 3 * cfg["width"] / a[2] + [cfg["width"] / 2, cfg["width"] * 8 / 9]) - 0.5

    h.ref64 = dict(
        tip=project([0.0, -length, 0.0]),
        base=project([0.0, 14.0, 0.0]),
        mark=project([0.0, mid, -6.6]),
    )
    h.p65 = dict(
        arm=arm,
        uv=atlas,
        rot=rot.astype("f"),
        rep=rep,
        slot=i,
        length=length,
        tau=library["tau"][i],
        modes=library["modes"][i],
        jac=library["det"][i],
    )
    return cfg, h
