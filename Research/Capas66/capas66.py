"""Etiquetas de la escena en la misma cámara que produjo el MP4. Exclusivas del supervisor."""

import hashlib
import json
from pathlib import Path
from unittest.mock import patch

import centro50
import cv2 as cv
import numpy as np
from banco51 import transport
from crear65 import local_library
from escena import LIGHT
from fisica import lighting, unit
from motor65 import contact, locked
from piel65 import plate

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1] / "build/r66"
OUT = HERE.parents[2] / "outputs/Capilar-66"
H, W, N = 80, 48, 64
NAMES = ("tejido", "operador", "sombra", "reflejo", "huella", "deficit", "relleno")


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def save(p, r):
    p.write_text(json.dumps(r, ensure_ascii=False, indent=2, allow_nan=False) + "\n")


def scene(seed, stage):
    # Capturar el peso físico de la huella antes del cambio de albedo.
    registered = []
    old = centro50.original

    def instrument(d, center, rot, pigment, sat, delta):
        z, p, norm, color, flash, w = old(d, center, rot, pigment, sat, delta)
        good = np.isfinite(z)
        s = np.zeros(z.shape, "f")
        s[good] = 0.052 * lighting(norm[good], -unit(d[good]), LIGHT)[1]
        area = np.zeros(z.shape, "f")
        area[good] = w
        registered.append((s, area))
        return z, p, norm, color, flash, w

    with patch.object(centro50, "original", instrument):
        cfg, h = plate(stage, seed, "movil", False, local_library(seed))
    assert h.n == len(registered)
    spec = np.zeros_like(h.depth, dtype="f")
    for j, (s, a) in enumerate(registered):
        spec[h.owner == j] = s[h.owner == j]
    h.foot = registered[h.target][1] * (h.owner == h.target)
    h.fixedSpec = spec
    return cfg, h


def samples(fps, n):
    # Rejilla de 4 Hz anclada al comienzo del archivo. Sin usar el instante de retirada.
    return np.array([round(j * fps / 4) for j in range(N) if round(j * fps / 4) < n], int)


def decode(path, indices):
    c = cv.VideoCapture(str(path))
    assert c.isOpened()
    sequence = []
    for k in range(int(indices[-1]) + 1):
        if not c.grab():
            raise ValueError("Película incompleta")
        if k in indices:
            ok, frame = c.retrieve()
            assert ok
            sequence.append(cv.resize(frame, (W, H), interpolation=cv.INTER_AREA))
    c.release()
    return np.stack(sequence)


def warp(x, pts):
    # OpenCV permite como máximo cuatro canales para esta interpolación.
    return np.concatenate(
        [cv.remap(x[..., a : a + b], pts, None, cv.INTER_LINEAR)[:, 0] for a, b in ((0, 4), (4, 3))],
        axis=-1,
    )


def target(h, r, cam, truth, indices):
    """Pistas registradas de cada causa antes de la gamma. Nunca forman parte de la entrada."""
    t, d = truth
    y, ix, _, reference, _ = locked(h, h, r, t)
    np.testing.assert_allclose(reference, d)
    fps = r["fps"]
    w = r["width"]
    idx = h.layers[h.target][0]
    weight = h.foot.flat[idx]
    assert len(idx) == len(ix)
    loc, xx, yy, bright, trail = h.light(r, t, w)
    flash = h.layers[h.other]
    pixels = (cam.y, cam.x)
    raw = np.zeros((*h.owner.shape, len(NAMES)), np.float32)
    raw[..., 0] = h.owner >= 0
    raw[..., 3] = h.fixedSpec
    maps = []
    for k in indices:
        sec = t[k]
        a = raw.copy()
        f = a.reshape(-1, 7)
        if sec >= 0:
            # La huella puede existir en un control de presión sin cambio de absorción.
            f[idx, 4] = weight
            f[idx, 5] = weight * y[k, ix]
            # Cambio positivo en los 0,5 s precedentes, limitado al tramo tras la retirada.
            j = max(round(r["start"] * fps), k - round(0.50 * fps))
            f[idx, 6] = weight * np.maximum(y[j, ix] - y[k, ix], 0.0)
            if r["neighbor"]:
                f[flash[0], 3] += flash[2][:, 0] * (0.1 * np.exp(-sec / 2.25))
        if sec > -1.6:
            delta = cam.cache[max(round(sec * fps), round(-1.25 * fps))][0]
            a[pixels] = warp(a, (cam.orig + delta)[:, None, :])
        if bright[k] > 0:
            px, py = trail[k]
            f[loc, 3] += (
                bright[k]
                * np.exp(-0.5 * ((xx - px) ** 2 + (yy - py) ** 2) / r["radius"] ** 2)
                * np.mean(r["tint"])
            )
        q = np.clip(max((-1.67 - sec) / 0.39, sec / r["release"]), 0.0, 1.0)
        if q < 1:
            op, _, shade = h.operator(q)
            atten = shade.copy()
            if r["contact65"]:
                atten = atten * contact(h, op, q, r["contact65"])
            a[..., 2] = (1.0 - atten) * a[..., 0]
            a[..., 3] *= atten
            f[op] = 0.0
            f[op, 1] = 1.0
        a[..., 3] *= a[..., 0]
        # Sombras en tejido visible, reflejo aditivo sobre esa piel. Ocultamiento antes de la PSF.
        a = cv.GaussianBlur(a, (0, 0), h.sigma)
        if sec > 0:
            n = round(sec * fps) - 1
            if r["tilt"] or r["shine62"]:
                _, light, spot, _ = cam.lookup[n]
                current = warp(a, h.baseMaps[n])
                current[:, 3] = current[:, 3] * light[:, 0] + spot[:, 0] * current[:, 0]
                a[pixels] = current
            a = cv.warpAffine(
                a,
                transport(r, sec).astype("f"),
                (w, len(a)),
                flags=cv.INTER_LINEAR,
                borderMode=cv.BORDER_REPLICATE,
            )
        a[..., 3] /= 0.08
        z = (
            cv.resize(a, (W, H), interpolation=cv.INTER_AREA)
            if a.shape[2] <= 4
            else np.concatenate(
                [cv.resize(b, (W, H), interpolation=cv.INTER_AREA) for b in (a[..., :4], a[..., 4:])],
                axis=2,
            )
        )
        z = np.clip(z, 0.0, 1.0)
        assert np.all(z[:, :, 0] + z[:, :, 1] <= 1.001)
        assert np.max(z[:, :, 5:] - z[:, :, 4:5]) < 1.0e-4
        maps.append(np.rint(z * 255).astype("u1"))
    return np.stack(maps)
