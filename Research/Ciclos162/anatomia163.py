"""Identidad espacial de la zona visible. Solo píxeles, puntos y tiempo del archivo."""

import cv2 as cv
import numpy as np
from silueta160 import evidence


def fingerprint(image, pts):
    # Centro, eje transversal y eje hacia la falange estimados en esta ventana.
    c = pts[0]
    u = (pts[5] - pts[9]) / 2
    v = (pts[7] - pts[11]) / 2
    a, b = np.meshgrid(np.linspace(-0.85, 0.85, 13), np.linspace(-0.85, 0.85, 13))
    grid = c + a[..., None] * u + b[..., None] * v
    y = cv.remap(
        image.astype("f"),
        grid.astype("f"),
        None,
        cv.INTER_LINEAR,
        borderMode=cv.BORDER_REPLICATE,
    )
    gray = 0.7 * y[..., 2] + 0.3 * y[..., 1]
    texture = gray - cv.GaussianBlur(gray, (7, 7), 1.5)
    return texture.ravel(), float(np.sqrt(np.mean(texture**2)))


def assess(images, points):
    sides = []
    textures = []
    strengths = []
    width = []
    for image, p in zip(images, points, strict=True):
        sides.append(evidence(image, p))
        tex, strength = fingerprint(image, p)
        textures.append(tex)
        strengths.append(strength)
        width.append(float(np.linalg.norm(p[5] - p[9])))
    tex = np.array(textures)
    unit = tex / np.maximum(np.linalg.norm(tex, axis=1, keepdims=True), 1.0e-6)
    corr = float(np.median(unit[1:] @ unit[0]))
    visible = sum(x >= 10 for x in sides)
    stable = min(width) > 3 and max(width) < 2 * min(width)
    # Si no hay textura discriminante, exigir bordes bilaterales persistentes.
    textured = min(strengths) > 0.55
    compatible = not textured or corr > -0.15
    ok = stable and compatible and visible >= (3 if textured else 4)
    return dict(
        accepted=bool(ok),
        edges=sides,
        width=width,
        texture=strengths,
        correlation=corr,
        visible=visible,
        textured=bool(textured),
    )


def locate(t, x):
    from atlas80 import segment, run, points
    from previo80 import engine

    seg = segment(t, x)
    if isinstance(seg, str):
        return None
    z, q = run(engine().tracker, x[seg["ids"]][None])
    p = points(t, x, seg, z[0], q[0])
    if isinstance(p, str):
        return None
    # Ninguna etiqueta de mano, condición ni tiempo verdadero.
    ids = [14, 18, 30, 48]
    images = [
        cv.resize(x[seg["ids"][j]], (144, 256), interpolation=cv.INTER_LINEAR)
        for j in ids
    ]
    coords = (p["xy"][ids] + 0.5) * np.array([3, 3.2]) - 0.5
    return assess(images, coords)


def inspect(path):
    from atlas80 import decode

    return locate(*decode(path))
