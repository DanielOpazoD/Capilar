"""Proyección controlada de superficies sobre fotogramas sintéticos de Capilar."""

from pathlib import Path
from hashlib import sha256
import json
import cv2 as cv
import numpy as np

HERE = Path(__file__).resolve().parent
BUILD = HERE.parents[2] / "build"
CASES = (
    "traslacion",
    "giro",
    "presion",
    "deriva",
    "destello",
    "foco",
    "luz",
    "oculto",
    "liso",
    "ruido",
)
N = 8
W = 96
GRID = np.stack(np.meshgrid(np.arange(W), np.arange(W)), 2).astype("f")


def sources(pilot):
    for k in [149] if pilot else [161, 167]:
        home = BUILD / f"ciclos{k - 5}" / str(k)
        for arm in ("prueba", "testigo"):
            bank = json.loads((home / (arm + ".json")).read_text())
            rows = [r for r in bank if r["index82"] == 0]
            assert len(rows) == 48
            for row in rows[:: (8 if pilot else 3)]:
                p = home / arm / "clips" / (row["key"] + ".mp4")
                assert sha256(p.read_bytes()).hexdigest() == row["sha"]
                cap = cv.VideoCapture(str(p))
                try:
                    success, img = cap.read()
                    assert success
                finally:
                    cap.release()
                full = cv.resize(img, (144, 256), interpolation=cv.INTER_AREA)
                xy = ((np.asarray(row["xy"]) + 0.5) * [3.0, 3.2] - 0.5).astype("f")
                offset = np.rint(xy[0]).astype("f") - W // 2
                image = cv.remap(
                    full,
                    GRID + offset,
                    None,
                    cv.INTER_LINEAR,
                    borderMode=cv.BORDER_REFLECT_101,
                )
                yield (
                    dict(campaign=k, seed=row["seed"], sha=row["sha"], key=row["key"]),
                    image,
                    xy - offset,
                )


def shape(center, radius, seed, index, case):
    rng = np.random.default_rng(seed + 800)
    yaw, pitch, roll = np.deg2rad(rng.uniform([14, 7, 4], [25, 17, 12])) * rng.choice(
        [-1, 1], 3
    )
    u = index / N
    wave = np.sin(2 * np.pi * u)
    gain = np.sin(np.pi * u)
    tx, ty = rng.uniform(3, 7, 2) * rng.choice([-1, 1], 2)
    if case == "deriva":
        movement = [tx * 1.5 * u, ty * u]
    else:
        movement = [tx * gain, ty * wave]
    if case in ("luz", "liso"):
        movement = [0.0, 0.0]
    turn = case in ("giro", "presion", "deriva", "destello", "foco", "oculto")
    rot = cv.Rodrigues(np.array([pitch * wave, yaw * gain, roll * gain]) * turn)[
        0
    ].astype("f")
    focal = float(rng.uniform(25, 42) * radius)
    compress = (
        0.21 * gain
        if case in ("presion", "deriva", "destello", "foco", "oculto")
        else 0.0
    )
    # El generador usa perfil asimétrico y profundidad variable, distintos del lector.
    axis = rng.uniform([1.65, 2.0], [2.35, 2.85]).astype("f")
    maxdepth = radius * rng.uniform(1.25, 1.9)
    amp = rng.uniform(0.75, 1.35)

    def project(xy):
        st = (xy - center) / radius
        a = st[..., 0]
        b = st[..., 1]
        d = (a / axis[0]) ** 2 + (b / axis[1]) ** 2
        depth = maxdepth * (np.sqrt(1 + d) - 1)
        radial = np.exp(-amp * ((a - 0.16) ** 2 + (b + 0.12) ** 2))
        x = radius * (a + compress * radial * (a + 0.24 * b))
        y = radius * (b + compress * radial * (0.56 * b - 0.12 * a))
        z = depth + compress * radius * radial
        x = x * (1 + depth / focal)
        y = y * (1 + depth / focal)
        proj = np.stack([x, y, z], -1) @ rot.T
        # Desproyección de la textura inicial y proyección pinhole posterior.
        factor = focal / (focal + proj[..., 2])
        return (
            center + np.array(movement, "f") + proj[..., :2] * factor[..., None]
        ).astype("f")

    return project


def draw(img, anchors, seed, case, index):
    center = anchors[0]
    radius = np.median(np.linalg.norm(anchors[5:] - center, axis=1))
    project = shape(center, radius, seed, index, case)
    truth = project(anchors)
    # Invertir en el dominio de la imagen sin entregar la transformación al registro.
    flow = project(GRID) - GRID
    source = GRID.copy()
    for _ in range(10):
        source = GRID - cv.remap(
            flow, source, None, cv.INTER_LINEAR, borderMode=cv.BORDER_REPLICATE
        )
    restored = cv.remap(source, truth[:, None, :], None, cv.INTER_LINEAR)[:, 0]
    assert np.max(np.linalg.norm(restored - anchors, axis=1)) < 0.20
    a = cv.remap(
        img, source, None, cv.INTER_LINEAR, borderMode=cv.BORDER_REFLECT_101
    ).astype("f")
    t = index / N
    pos = (source - center) / radius
    field = np.exp(-0.90 * (pos * pos).sum(2))
    if case in ("presion", "deriva", "destello", "foco", "oculto"):
        a += field[:, :, None] * np.array([-3, 15, 1], "f") * (1 - t) ** 1.2
    if case in ("destello", "luz"):
        spot = (GRID - center) / radius - [3.6 * t - 1.8, 0.25]
        shine = np.exp(-(spot * spot).sum(2) / 0.3)
        a = a * (1 + 0.095 * np.sin(2 * np.pi * t)) + shine[:, :, None] * 125
    if case == "foco":
        # Reflexión de otro tono y sombra desplazada, aplicadas en luz lineal.
        spot = (GRID - center) / radius - [0.4, 3.15 * t - 1.575]
        shine = np.exp(-2 * spot[:, :, 0] ** 2 - 4 * spot[:, :, 1] ** 2)
        shadow = np.clip(0.83 - 0.22 * np.tanh(2 * (spot[:, :, 0] - 0.3)), 0.5, 1.1)
        val = (a / 255.0) ** 2.2 * shadow[:, :, None] + shine[:, :, None] * [
            0.44,
            0.57,
            0.61,
        ]
        a = 255 * np.maximum(0, val) ** (1 / 2.2)
    if case == "ruido":
        a = noise(seed, index)
    if case == "oculto":
        # Bloque opaco sobre todas las anclas sin sombra de tejido anterior.
        a[np.linalg.norm(GRID - truth[0], axis=2) < radius * 1.48] = [155, 96, 46]
    if case == "liso":
        a[:] = np.array([115, 142, 186], "f")
    return np.clip(np.rint(a), 0, 255).astype("u1"), truth


def noise(seed, index):
    rng = np.random.default_rng(100 * seed + index)
    field = (GRID[:, :, 0] - 44) * 0.5 + np.hypot(
        GRID[:, :, 0] - 30, GRID[:, :, 1] - 35
    ) * 0.25
    val = np.array([115, 142, 186]) + field[:, :, None] + rng.normal(0, 2, (W, W, 3))
    return val.astype("u1")


def initial(img, case, seed):
    if case == "ruido":
        return noise(seed, 0)
    return np.full_like(img, [115, 142, 186]) if case == "liso" else img
