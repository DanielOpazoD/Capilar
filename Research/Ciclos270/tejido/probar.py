"""Cada secuencia se procesa dos veces con las mismas imágenes, en el plano y en superficie."""

import argparse
import numpy as np
from previo import START, AXIS, D, TYPES, Recent
from volumen import MARKS, curved, deformed
from malla import Surface
from identidad273 import Identity


def trial(seed, name, generate, old, stride):
    rows = []
    for i, (gray, pos, cover) in enumerate(generate(seed, name)):
        if i % stride:
            continue
        if i == 0:
            model = Surface(gray, START, AXIS)
            identity = [Identity(D), Identity(D)]
            if old:
                prior = Recent(gray, START, AXIS)
        predicted = model.track(gray)
        anchor = prior.locate(gray, i / 12)[1] if old else None
        record = [
            i,
            float(cover),
            np.nan if anchor is None else np.linalg.norm(pos[0] - anchor) / D,
        ]
        for j, result in enumerate(predicted):
            record.append(float(identity[j].update(result, i / 12)))
            if result is None:
                record.extend([np.nan] * 13)
                continue
            parameters, q = result
            record.extend(q)
            # Las posiciones de comprobación entran solo después del registro.
            coords = model.project(MARKS, parameters)
            record.extend(np.linalg.norm(coords - pos, axis=1) / D)
        rows.append(record)
    return np.array(rows)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("split", choices=["dev", "surface", "strain"])
    p.add_argument("dest")
    args = p.parse_args()
    res = []
    if args.split == "dev":
        specs = [(curved, i) for i in range(272001, 272009)] + [
            (deformed, i) for i in range(267401, 267417)
        ]
        for method, seed in specs:
            res.append(
                [trial(seed, name, method, False, 4) for name in ["vecino", "ausencia"]]
            )
            print(seed, flush=True)
            np.save(args.dest, res)
    else:
        method, base = (
            (curved, 272101) if args.split == "surface" else (deformed, 273101)
        )
        for seed in range(base, base + 24):
            res.append([trial(seed, name, method, True, 1) for name in TYPES])
            print(seed, flush=True)
        np.save(args.dest, res)
