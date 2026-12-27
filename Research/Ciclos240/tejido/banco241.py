"""Secuencias de desarrollo con movimiento y color conocidos sobre anatomía real."""

import cv2 as cv
import numpy as np
from fuentes230 import BUILD

C = np.array([48, 66], "f")
R = 19.5
GRID = np.indices((215, 96))[::-1].transpose(1, 2, 0).astype("f")
TIMES = np.arange(0.5, 10, 0.5)
# Puntos de prueba independientes de las dos disposiciones.
k = np.arange(41)
radius = 0.91 * np.sqrt((k + 0.5) / len(k))
phi = 2 * np.pi * k * 0.61803398875
EVAL = (radius[:, None] * np.stack([np.cos(phi), np.sin(phi)], 1)).astype("f")


def palms(pilot):
    with np.load(BUILD / "r64/fotos.npz", allow_pickle=False) as f:
        data = f["frames"]
        assert data.shape == (70, 240, 96, 3)
        return data[:30, :215] if pilot else data[30:, :215]


def transform(t, rate, amplitude, offset):
    phase = t * rate
    turn = amplitude * np.sin(phase + 0.34)
    rot = np.array([[np.cos(turn), np.sin(turn)], [-np.sin(turn), np.cos(turn)]], "f")

    def f(uv):
        u, v = uv[..., 0], uv[..., 1]
        relax = np.exp(-0.78 * ((u - 0.17) ** 2 + (v + 0.13) ** 2)) * (
            0.29 * np.exp(-t / 1.4) + 0.06 * np.sin(phase)
        )
        bend = 0.21 * (np.sqrt(1 + 0.74 * u**2 + 0.04 * v**2) - 1) * np.sin(0.7 * phase)
        x = u * (1 - 0.06 * np.sin(phase)) + bend + relax * (u + 0.15 * v)
        y = v * (1 + 0.04 * np.cos(phase)) + relax * (0.7 * v - 0.22 * u)
        d = offset * np.array([np.cos(phase), np.sin(phase)], "f")
        return C + R * (np.stack([x, y], -1).astype("f") @ rot) + d

    field = f((GRID - C) / R) - GRID
    inv = GRID.copy()
    for _ in range(10):
        inv = GRID - cv.remap(
            field, inv, None, cv.INTER_LINEAR, borderMode=cv.BORDER_REPLICATE
        )
    pos = f(EVAL)
    check = cv.remap(inv, pos[:, None], None, cv.INTER_LINEAR)[:, 0]
    if np.max(np.linalg.norm(check - (C + R * EVAL), axis=1)) > 0.09:
        raise ArithmeticError("Proyección inconsistente")
    return inv, pos


def sequence(image, index, seed):
    rng = np.random.default_rng(seed)
    t90 = rng.uniform(*[(1.5, 3), (3, 6), (6, 8), (6, 8)][index % 4])
    stop = rng.uniform(0.104, 0.126) if (index // 4) % 2 else 0.0
    wide = index % 2 == 1
    center = rng.uniform(-0.31, 0.31, 2).astype("f")
    rate = rng.uniform(0.7, 1.6)
    amplitude = rng.uniform(0.12, 0.22) * rng.choice([-1, 1])
    offset = rng.uniform([6.0, 3.0], [13.0, 10.0]).astype("f")
    cast = rng.uniform(0.09, 0.14)
    dose = rng.uniform(0.145, 0.255)
    stretch = rng.uniform(0.75, 1.45)
    for t in TIMES:
        inv, xy = transform(t, rate, amplitude, offset)
        phase = t * rate

        def stain(uv, t=t):
            x, y = (uv - center)[..., 0], (uv - center)[..., 1]
            patch = np.exp(-0.43 * ((1.12 * x) ** 2 + (0.91 * y) ** 2) ** 2)
            broad = np.exp(-0.43 * ((0.53 * x) ** 2 + (0.36 * y) ** 2) ** 2)
            footprint = 0.5 * patch + 0.5 * broad if wide else patch
            speed = 1 + 0.27 * np.tanh(1.55 * x - 0.92 * y)
            residual = max(stop, 10 ** (-((t / t90) ** stretch)))
            return dose * footprint * float(residual) ** speed

        signal = stain((inv - C) / R)
        bg = cv.remap(
            (image.astype("f") / 255) ** 2.2,
            inv,
            None,
            cv.INTER_LINEAR,
            borderMode=cv.BORDER_REPLICATE,
        )
        skin = bg * np.exp(signal[..., None] * np.array([0.15, 1, -0.09], "f"))
        drift = cast * np.sin(0.72 * phase + 0.41)
        lit = skin * np.exp(drift * np.array([0.7, 1, 0.83], "f"))
        a, b = ((GRID - xy.mean(0)) / R).transpose(2, 0, 1)
        spec = 0.19 * np.exp(
            -1.45 * (a - 1.05 * np.sin(phase)) ** 2
            - 2.6 * (b - 0.33 * np.cos(phase)) ** 2
        )
        shade = np.exp(0.095 * np.tanh(0.71 * a + 0.58 * b + np.sin(phase)))
        glare = lit * shade[..., None].astype("f") + spec[..., None].astype(
            "f"
        ) * np.array([0.84, 1, 1.08], "f")
        noise = rng.normal(0, 0.001, image.shape).astype("f")
        # Prueba de transporte cromático. Se altera solo el verde de cámara.
        green_only = skin * np.exp(drift * np.array([0, 1, 0], "f"))
        outputs = np.stack([skin, lit, glare, green_only]) + noise
        frames = np.rint(255 * np.clip(outputs, 0, 1) ** (1 / 2.2)).astype("u1")
        yield frames, xy, stain(EVAL), wide


def controls(image, other):
    glove = image.copy()
    inside = np.linalg.norm((GRID - C) / R, axis=2) < 1.68
    glove[inside] = [186, 138, 71]
    half = image.copy()
    half[inside & (GRID[..., 0] >= C[0])] = other[inside & (GRID[..., 0] >= C[0])]
    return [other, glove, half]
