"""Escenas sintéticas con la posición de un punto material conocida en cada instante."""

import numpy as np
import cv2 as cv

W, H = 224, 152
D = 54
START = np.array([98.0, 53.0])
AXIS = np.array([0.0, D])
R = 42
Y, X = np.mgrid[-R:92, -R:R].astype("f")
U = X / D
V = Y / D
SHAPE = (U**2 + np.minimum(0, V) ** 2) < 0.48**2
CORE = np.exp(-((U / 0.29) ** 2 + (V / 0.37) ** 2))
BASE = np.full((H, W), 41.0, "f")
TYPES = ("visible", "vecino", "guante", "ausencia")


def pattern(seed, glove=False):
    rng = np.random.default_rng(seed)
    grains = cv.GaussianBlur(rng.standard_normal(X.shape).astype("f"), (0, 0), 0.65)
    rough = cv.resize(rng.standard_normal((18, 12)).astype("f"), X.shape[::-1])
    ridges = 7 * np.sin(Y * 1.17 + np.sin(X * 0.075) + rng.uniform(-3, 3))
    folds = -23 * np.exp(-(((V - 0.65 - 0.02 * np.sin(8 * U)) / 0.035) ** 2))
    return (
        116 + 2 * grains + 3 * rough
        if glove
        else 146 + 17 * grains + 9 * rough + ridges + folds
    ) - 55 * U**2


def draw(dst, tex, point, angle):
    affine = cv.getRotationMatrix2D((R, R), angle, 1)
    affine[:, 2] += point - R
    y = cv.warpAffine(tex.astype("f"), affine, (W, H))
    alpha = cv.warpAffine(SHAPE.astype("f"), affine, (W, H))
    dst[:] = alpha * y + (1 - alpha) * dst


def scenario(seed, name):
    subject = pattern(seed)
    other = pattern(seed + 50000)
    neighbor = pattern(seed + 10000)
    # Parte de las crestas puede coincidir, aunque el tejido sea distinto.
    similar = 0.68 * subject + 0.32 * other if seed % 4 == 0 else other
    glove = pattern(seed + 40000, True)
    duration = (6.25, 7.75)[seed % 2]
    phase = seed * 0.317
    for i in range(121):
        t = i / 12
        cover = (name in ("vecino", "guante") and 48 <= i < 57) or (
            name == "ausencia" and i >= 48
        )
        reappear = name in ("vecino", "guante") and i >= 57
        position = START + D * np.array(
            [0.14 * np.sin(1.7 * t), 0.13 * np.sin(1.3 * t)]
        )
        if reappear:
            position += D * np.array([0.32, -0.07])
        angle = (6 + seed % 7) * np.sin(1.24 * t)
        scene = BASE.copy()
        draw(scene, neighbor, position + [-61, 4], angle - 2)
        draw(scene, other, position + [61, -6], angle + 1)
        if cover:
            draw(scene, glove if name == "guante" else similar, position, angle)
        else:
            residual = 10 ** (-t / duration)
            draw(scene, subject + 35 * residual * CORE, position, angle)
        dx = np.arange(W, dtype="f")
        light = 15 * np.sin(phase + 1.4 * t) + 26 * np.exp(
            -(((dx - 108 - 90 * np.cos(0.83 * t + phase)) / 17) ** 2)
        )
        gray = (
            np.rint(cv.GaussianBlur(scene + light, (3, 3), 0.54))
            .clip(0, 255)
            .astype("u1")
        )
        yield gray, position, cover
