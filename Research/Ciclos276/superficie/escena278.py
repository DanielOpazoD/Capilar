"""Medición de color sobre una malla proyectada. Ni ángulos ni oclusiones entran al reloj."""

import sys
from pathlib import Path
import numpy as np
import cv2 as cv

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "Ciclos270/tejido"))
from previo import START, AXIS, D, H, W, pattern
from volumen import orient, render, X, Y
from escenas import U, V
from malla import Surface, sample
from identidad273 import Identity

cv.setNumThreads(1)
y, x = np.mgrid[-0.18:0.181:0.04, -0.18:0.181:0.04].astype("f")
disk = np.column_stack([x.ravel(), y.ravel()])
disk = disk[np.linalg.norm(disk, axis=1) < 0.18]
patches = np.vstack([disk, disk + [0, 0.59], disk + [0, 0.94]]).astype("f")


def movie(seed, stop, occlusion):
    rng = np.random.default_rng(seed)
    t90 = rng.uniform(6, 7.98)
    shape = rng.uniform(0.85, 1.65)
    phase = rng.uniform(-np.pi, np.pi)
    yaw = rng.uniform(0.12, 0.32)
    pitch = rng.uniform(0.045, 0.20)
    texture = pattern(seed).astype("f")
    wrinkle = cv.GaussianBlur(rng.normal(size=texture.shape).astype("f"), (0, 0), 2)
    resting = 0.77 + 0.08 * wrinkle + 0.02 * np.cos(7 * U)
    pressure = 0.18 * np.exp(-((U / 0.255) ** 2 + (V / 0.235) ** 2))
    neighbor = pattern(seed + 45321).astype("f")
    glove = pattern(seed + 7891, True).astype("f")
    cap = rng.uniform(0.101, 0.135)
    level = rng.uniform(0.06, 0.15)
    for i in range(-1, 121):
        # Un cuadro inicial de reposo, luego la retirada ya permite ver el centro.
        t = max(0, i / 12)
        deficit = 10 ** (-((t / t90) ** shape))
        if stop:
            deficit = max(deficit, cap)
        if i < 0:
            deficit = 0
        cover = occlusion and 49 <= i <= 56
        shift = np.array([0.22, -0.06]) if occlusion and i > 56 else np.zeros(2)
        center = START + D * (
            shift + np.array([0.16 * np.sin(1.9 * t), 0.12 * np.sin(1.45 * t)])
        )
        mat = orient(yaw * np.sin(1.3 * t), pitch * np.sin(1.8 * t), 0.13 * np.sin(t))
        strain = level * (1 - np.exp(-t / 1.7))
        scene = np.full((H, W), 44.0, "f")
        render(scene, neighbor, center + [65, 0], mat, 0, 0)
        render(scene, neighbor, center + [-64, 0], mat, 0, 0)
        red = scene.copy()
        green = 0.76 * scene
        render(red, glove if cover else texture, center, mat, strain, 0)
        render(
            green,
            0.9 * glove if cover else texture * (resting + pressure * deficit),
            center,
            mat,
            strain,
            0,
        )
        glare = 22 * np.exp(-(((X - 121 + 67 * np.cos(0.93 * t + phase)) / 14) ** 2))
        gain = 1 + 0.09 * np.sin(t + phase)
        for j, v in enumerate([red, green]):
            v *= gain * (1 + 0.04 * j * np.sin(0.84 * t))
            v += glare
            v[:] = cv.GaussianBlur(v, (5, 5), 0.9) + rng.normal(0, 1, v.shape)
        yield i, t90, cover, np.stack([red, green], 2).round().clip(0, 255).astype("u1")


def measure(stream):
    registrations = []
    records = []
    for i, img in stream:
        if i == -1:
            tracker = Surface(img[:, :, 0], START, AXIS)
            registrations = [Identity(D), Identity(D)]
        estimates = tracker.track(img[:, :, 0])
        row = []
        for ident, v in zip(registrations, estimates, strict=True):
            if not ident.update(v, i / 12):
                row.append([np.nan] * 3)
                continue
            xy = tracker.project(patches, v[0])
            rgb = sample(img.astype("f"), xy).reshape(3, len(disk), 2)
            row.append(np.log(rgb[:, :, 1].clip(2) / rgb[:, :, 0].clip(2)).mean(1))
        records.append(row)
    return np.array(records)


def trial(seed, cover):
    return [
        measure((i, img) for i, t, o, img in movie(seed, stop, cover))
        for stop in [False, True]
    ]


if __name__ == "__main__":
    directory = Path(sys.argv[1])
    for k in range(int(sys.argv[2]), int(sys.argv[3])):
        data = np.stack([trial(k, occ) for occ in (False, True)])
        truth = next(movie(k, False, False))[1]
        np.savez(directory / f"{k}.npz", data=data, t=truth)
        print(k, truth, flush=True)
