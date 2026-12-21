"""Aplicar la regla ciega por video. El adaptador no recibe manifiestos ni etiquetas."""

import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2 as cv

from indicador218 import pelicula

BUILD = Path(__file__).resolve().parents[3] / "build"
ROOT = BUILD / "ciclos216/frontera"


def init():
    cv.setNumThreads(1)


def main():
    with ProcessPoolExecutor(5, initializer=init) as pool:
        for batch, n in ((210, 256), (216, 128)):
            output = ROOT / f"resultados{batch}.json"
            scores = {}
            for group in ("frontera", "fina", "fuerte"):
                paths = sorted(
                    (BUILD / f"ciclos{batch}" / group / "reto/clips").glob("*.mp4")
                )
                if len(paths) != n:
                    raise ValueError((batch, group, len(paths)))
                scores[group] = {
                    path.stem: value
                    for path, value in zip(
                        paths, pool.map(pelicula, paths), strict=True
                    )
                }
                print(batch, group, len(paths), flush=True)
            output.write_text(json.dumps(scores, allow_nan=False))


if __name__ == "__main__":
    main()
