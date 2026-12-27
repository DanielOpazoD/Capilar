"""Recortes de desarrollo. Los cuadros, rutas y nombres se mantienen en el equipo."""

from pathlib import Path
import numpy as np
import cv2 as cv

HERE = Path(__file__).resolve().parent
BUILD = HERE.parents[2] / "build"
WIDTH = 96
HEIGHT = 144
X, Y = np.meshgrid(np.arange(WIDTH), np.arange(HEIGHT))
GRID = np.stack([X, Y], 2).astype("f")
CENTER = np.array([48.0, 44.0], "f")
RADIUS = 13.0
phase = np.arange(8) * np.pi / 4
ring = np.stack([np.cos(phase), np.sin(phase)], 1)
ANCHORS = (
    CENTER + RADIUS * np.vstack([np.zeros((1, 2)), 0.52 * ring[::2], ring])
).astype("f")
# Coordenadas de desarrollo sobre las vistas de selección reducidas a 450 × 410.
# Cada tupla contiene una ubicación distal libre, otra proximal y el diámetro.
# Son dorsos sobre otros sitios de compresión. No son pulpejos de referencia.
MARKS = (
    (96, 172, 101, 130, 36),
    (187, 135, 137, 125, 34),
    (122, 172, 132, 129, 34),
    (102, 172, 110, 131, 34),
    (183, 108, 136, 103, 35),
    (135, 166, 146, 120, 34),
    (170, 154, 126, 144, 35),
    (98, 160, 111, 113, 34),
    (256, 113, 304, 126, 35),
    (87, 164, 91, 121, 34),
    (166, 153, 121, 144, 35),
    (101, 155, 111, 115, 32),
    (104, 155, 38, 167, 46),
    (122, 77, 132, 28, 66),
    (84, 61, 87, 31, 61),
    (119, 98, 125, 55, 59),
    (99, 158, 120, 88, 72),
    (106, 87, 111, 35, 65),
)
ORDINALS = [*range(3, 15), 34, 37, 38, 39, 40, 41]


def palms(pilot):
    with np.load(BUILD / "r64/fotos.npz") as bank:
        # Solo recortes de desarrollo extraídos por Fidelidad64 desde split train.
        f = bank["frames"]
        assert f.shape == (70, 240, 96, 3)
        for i in range(30) if pilot else range(30, 70):
            a = cv.resize(f[i], (64, 160), interpolation=cv.INTER_AREA)[:HEIGHT]
            yield cv.copyMakeBorder(a, 0, 0, 16, 16, cv.BORDER_REPLICATE)


def crop(image, mark, scale=2):
    h, w = image.shape[:2]
    factor = min(450 / w, 410 / h)
    x, y, u, v, d = mark
    unit = np.array([u - x, v - y], "f")
    unit /= np.linalg.norm(unit)
    lateral = np.array([unit[1], -unit[0]], "f")
    grid = (
        np.indices((HEIGHT * scale, WIDTH * scale), dtype="f")[::-1].transpose(1, 2, 0)
        + 0.5
    ) / scale - 0.5
    xy = (grid - CENTER) @ np.stack([lateral, unit]) * d / 64
    xy = (xy + np.array([x + 0.5, y + 0.5], "f")) / factor - 0.5
    return cv.remap(image, xy, None, cv.INTER_LINEAR, borderMode=cv.BORDER_REPLICATE)


def clips():
    from entradas156 import available

    records = list(available())
    assert len(records) == 70
    # No se usa la selección de los otros sitios o instrumentos para calibrar el lector.
    for n, mark in zip(ORDINALS, MARKS, strict=True):
        path, src, _ = records[n]
        assert src == ("finger" if n >= 37 else "evidence2")
        cap = cv.VideoCapture(str(path))
        try:
            start = int(cap.get(cv.CAP_PROP_FRAME_COUNT) * 0.35)
            cap.set(cv.CAP_PROP_POS_FRAMES, start)
            frames = []
            for j in range(13):
                ok, img = cap.read()
                assert ok
                if j % 2 == 0:
                    frames.append(crop(img, mark))
        finally:
            cap.release()
        yield np.stack(frames)
