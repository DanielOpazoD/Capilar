"""Exploración posterior sobre nuevos movimientos, operadores y orientaciones."""

import argparse
from pathlib import Path

import cv2 as cv
import numpy as np

from banco241 import GRID, C, R, palms
from mapa241 import GROUPS, UV, Map241

cv.setNumThreads(1)


def support(sample, key):
    part = GROUPS[key]
    keep = sample.valid[part]
    uv = UV[part]
    # Exigir al menos una zona periférica de cada cuadrante.
    return bool(
        keep.any()
        and all(
            np.any(keep & (uv[:, 0] * i > 0.20) & (uv[:, 1] * j > 0.20))
            for i in [-1, 1]
            for j in [-1, 1]
        )
    )


def check():
    photos = palms(True)
    rows = np.zeros((len(photos), 8, 3, 2, 2), bool)
    for i, photo in enumerate(photos):
        other = photos[(i + 11) % len(photos)]
        mapper = Map241(photo, C, [0, R])
        for j in range(8):
            angle = j * np.pi / 4 + 0.16
            m = cv.getRotationMatrix2D(
                tuple(map(float, C)), 6 * np.cos(angle + 0.75), 1.0
            )
            m[:, 2] += [4 * np.cos(angle), 3 * np.sin(angle)]
            center = m @ [*C, 1.0]
            rotated = cv.warpAffine(
                photo,
                m,
                (photo.shape[1], photo.shape[0]),
                borderMode=cv.BORDER_REPLICATE,
            )
            uv = (GRID - center) / R
            covered = (np.linalg.norm(uv, axis=2) < 1.62) & (
                uv @ [np.cos(angle), np.sin(angle)] >= 0
            )
            for n, operator in enumerate([None, other, np.array([170, 133, 85])]):
                frame = rotated.copy()
                if n:
                    frame[covered] = operator[covered] if n == 1 else operator
                sample = mapper.read(frame)
                for k, key in enumerate(["trece", "mapa"]):
                    rows[i, j, n, k] = [
                        sample.summary(key) is not None,
                        support(sample, key),
                    ]
    return rows


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("dest", type=Path)
    args = p.parse_args()
    table = check()
    print(table.sum((0, 1)))
    np.savez_compressed(args.dest, control=table)
