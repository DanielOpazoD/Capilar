"""Comparación cuadro a cuadro, sin guardar imágenes ni introducir la verdad al seguir."""

from pathlib import Path
import argparse, sys
import numpy as np
from escenas import TYPES, START, AXIS, D, scenario
from identidad import Identity

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "Ciclos258/continuidad"))
from puente import Connect


def run(seed, name):
    out = []
    for i, (image, pos, missing) in enumerate(scenario(seed, name)):
        if i == 0:
            old = Connect(START * 3, AXIS * 3)
            new = Identity(image, START, AXIS)
        shift, bridge = old.track(i / 12, image)
        linked = None if shift is None else START + shift / 3
        found = new.locate(image)

        def error(estimate):
            return np.nan if estimate is None else np.linalg.norm(estimate - pos) / D

        out.append(
            [missing, error(None if bridge else linked), error(linked), error(found)]
        )
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("split", choices=["dev", "exam"])
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    result = []
    for seed in range(267001, 267025) if args.split == "dev" else range(267101, 267165):
        result.append([run(seed, name) for name in TYPES])
        print(seed, flush=True)
        np.save(args.file, result)
