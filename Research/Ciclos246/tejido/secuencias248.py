"""Desafío posterior de registro entre cuadros consecutivos con intrusiones."""

import sys
from pathlib import Path

import cv2 as cv
import numpy as np
from fuentes230 import CENTER, RADIUS, clips

from puente248 import Neighbor, advance

cv.setNumThreads(1)


def challenge():
    seq = list(clips())
    c = (CENTER + 0.5) * 2 - 0.5
    r = 2 * RADIUS
    records = np.zeros((len(seq), 6, 5, 3), bool)
    for i, frames in enumerate(seq):
        reader = Neighbor(frames[0], c, [0, r])
        prev = [None] * 5
        for j, frame in enumerate(frames[1:]):
            u = (np.indices(frame.shape[:2])[::-1].transpose(1, 2, 0) - c) / r
            direction = np.array([np.cos(i + 0.3), np.sin(i + 0.3)])
            disk = np.linalg.norm(u, axis=2) < 0.33
            edge = (np.linalg.norm(u, axis=2) < 1.5) & (u @ direction > 0.62 - 0.28 * j)
            for k in range(5):
                current = frame.copy()
                if k and j >= 2:
                    region = disk if k <= 2 else edge
                    current[region] = (
                        seq[(i + 11) % len(seq)][j + 1][region]
                        if k % 2
                        else [212, 151, 96]
                    )
                obs = reader.observe(current)
                accepted, _, prev[k] = advance(obs, prev[k])
                records[i, j, k] = [
                    obs[0].admitted[1],
                    obs[0].admitted[2],
                    accepted is not None,
                ]
    return records


if __name__ == "__main__":
    rows = challenge()
    print(rows[:, :, 0].sum((0, 1)), rows[:, 2:, 1:].sum((0, 1)))
    np.savez_compressed(Path(sys.argv[1]), records=rows)
