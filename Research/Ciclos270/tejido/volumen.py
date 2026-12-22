"""Generador independiente de la estimación. La superficie texturada se proyecta en cámara ortográfica."""

import cv2 as cv
import numpy as np
from previo import W, H, R, D, START, scenario, pattern, distorted

cv.setNumThreads(1)
# Lugares de comprobación que no forman parte de las entradas del estimador.
MARKS = np.array(
    [
        [0, 0],
        [-0.25, 0.03],
        [0.25, 0.03],
        [0, -0.24],
        [-0.19, 0.34],
        [0.19, 0.34],
        [0, 0.65],
    ],
    "f",
)
Y, X = np.mgrid[:H, :W].astype("f")
RADIUS = 0.48


def orient(yaw, pitch, angle):
    c, s = np.cos(yaw), np.sin(yaw)
    b, t = np.cos(pitch), np.sin(pitch)
    r, u = np.cos(angle), np.sin(angle)
    return np.array([[r, -u], [u, r]], "f") @ np.array(
        [[c, 0, s], [s * t, b, -c * t]], "f"
    )


def surface(u, v, strain):
    depth = (
        np.sqrt(np.maximum(0.002, RADIUS**2 - u * u - np.minimum(v, 0) ** 2)) - RADIUS
    )
    f = strain * np.exp(-(u * u + v * v) / 0.43)
    return (
        u * (1 - f),
        v * (1 + 0.55 * f),
        depth * (0.93 + 0.07 * np.cos(4 * v)) + 0.28 * f * (u * u + v * v),
    )


def project(uv, mat, strain, center):
    return center + D * (np.stack(surface(*uv.T, strain), -1) @ mat.T)


def render(scene, texture, center, mat, strain, recovery):
    # Inversión numérica de la proyección, sin pasar estos mapas al rastreador.
    x0, y0 = np.rint(center).astype(int)
    crop = np.s_[max(0, y0 - 39) : min(H, y0 + 96), max(0, x0 - 55) : min(W, x0 + 55)]
    x = (X[crop] - float(center[0])) / D
    y = (Y[crop] - float(center[1])) / D
    inv = np.linalg.inv(mat[:, :2])
    f, g = inv @ mat[:, 2]
    a = inv[0, 0] * x + inv[0, 1] * y
    b = inv[1, 0] * x + inv[1, 1] * y
    u, v = a, b
    for _ in range(5):
        h, j, z = surface(u, v, strain)
        u, v = a + (u - h) - f * z, b + (v - j) - g * z
    alpha = np.clip((RADIUS - np.sqrt(u * u + np.minimum(v, 0) ** 2)) * D + 0.5, 0, 1)
    patch = cv.remap(
        texture,
        (u * D + R).astype("f"),
        (v * D + R).astype("f"),
        cv.INTER_LINEAR,
        borderMode=cv.BORDER_REPLICATE,
    )
    highlight = np.exp(-(((u - 0.11) / 0.27) ** 2) - (v / 0.34) ** 2)
    # Sombreado dependiente de la inclinación lateral.
    sample = patch + recovery * highlight + 45 * mat[0, 2] * u
    scene[crop] = alpha * sample + (1 - alpha) * scene[crop]


def curved(seed, name):
    rng = np.random.default_rng(seed)
    tex = pattern(seed).astype("f")
    other = pattern(seed + 70000).astype("f")
    alias = 0.68 * tex + 0.32 * other if seed % 4 == 0 else other
    glove = pattern(seed + 30000, True).astype("f")
    neighbor = pattern(seed + 40000).astype("f")
    phase = rng.uniform(-3, 3)
    yaw = rng.uniform(0.20, 0.38)
    pitch = rng.uniform(0.08, 0.24)
    tilt = rng.uniform(0.10, 0.24)
    level = rng.uniform(0.06, 0.17)
    for i in range(121):
        t = i / 12
        cover = (name in ("vecino", "guante") and 48 <= i < 57) or (
            name == "ausencia" and i >= 48
        )
        jump = name in ("vecino", "guante") and i >= 57
        center = START + D * np.array(
            [0.16 * np.sin(1.6 * t) + 0.32 * jump, 0.11 * np.sin(2 * t) - 0.08 * jump]
        )
        mat = orient(
            yaw * np.sin(t * 1.52), pitch * np.sin(t * 1.2), tilt * np.sin(1.31 * t)
        )
        strain = level * (1 - np.exp(-t / 1.5))
        pos = project(MARKS, mat, strain, center)
        img = np.full((H, W), 46.0, "f")
        render(img, neighbor, center + [-65, 6], mat, 0, 0)
        render(img, other, center + [64, 4], mat, 0, 0)
        sample = tex if not cover else glove if name == "guante" else alias
        render(img, sample, center, mat, strain, 0 if cover else 32 * 10 ** (-t / 6.95))
        img += 12 * np.sin(t + phase) + 33 * np.exp(
            -(((X - 110 + 74 * np.cos(t + phase)) / 15) ** 2)
        )
        blur = 0.78 + 0.3 * np.sin(t * 2.3 + phase)
        img = cv.GaussianBlur(img, (5, 5), blur) + rng.normal(0, 1.2, img.shape)
        yield np.clip(np.rint(img), 0, 255).astype("u1"), pos, cover


def deformed(seed, name):
    rng = np.random.default_rng(seed)
    for i, (image, pos, cover) in enumerate(scenario(seed, name)):
        gray = distorted(image, pos, i, seed, rng)
        t = i / 12
        angle = (6 + seed % 7) * np.sin(1.24 * t) * np.pi / 180
        pts = MARKS @ orient(0, 0, -angle)[:, :2].T
        # Resolver la deformación inversa del generador de 267.
        u, v = pts.T
        for _ in range(10):
            r = np.exp(-(u * u + v * v) / 0.85**2)
            amp = (0.07 + 0.04 * (seed % 4)) * (1 - np.exp(-t / 1.8))
            u = pts[:, 0] - r * (amp * u + 0.08 * np.sin(1.5 * t) * v)
            v = pts[:, 1] + r * amp * 0.45 * v
        yield gray, pos + D * np.stack([u, v], 1), cover
