"""Bancos disjuntos. La decisión 663C se calcula sin proporcionar las etiquetas."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import torch
from objetivo608 import family

from factorial667 import render

WORK = Path(__file__).resolve().parents[2] / "build/ciclos667"
BLOCK = 32
SPLITS = {
    "cal": [
        ("factorial", 15200000, 512),
        ("590", 15300000, 512),
        ("596", 15400000, 512),
    ],
    "replica": [
        ("factorial", 16200000, 512),
        ("borde", 16300000, 512),
        ("590", 16400000, 512),
        ("596", 16500000, 512),
        ("copia", 16600000, 128),
    ],
    "test": [
        ("factorial", 15500000, 768),
        ("borde", 15600000, 768),
        ("590", 15700000, 768),
        ("596", 15800000, 768),
        ("copia", 15900000, 256),
    ],
}


def make(name, start):
    if name in ("factorial", "borde"):
        z, q, pos, t, target = render(BLOCK, start, held=name == "borde")
        data = [v.numpy() for v in (z, q, pos, t)]
        red = target[:, :, 0].numpy()
        kind = np.tile(["llega", "parcial", "tardia", "sinTejido"], BLOCK * 2)
        if name == "borde":
            # La primera luz comparte el filtro temporal, pero no el borde móvil.
            mask = np.arange(BLOCK * 8) % 8 >= 4
            return tuple(a[mask] for a in (*data, red, kind))
        return (*data, red, kind)
    engine = "590" if name == "copia" else name
    rows = []
    for seed in range(start, start + BLOCK):
        fam, ideal = family(engine, seed, shift=(seed % 5 == 0))
        for i, row in enumerate(fam):
            if name == "copia" and i not in (0, 6):
                continue
            label = "copia" if i == 6 and name == "copia" else row[0]
            t = row[1] if i == 0 else (9.0 if i == 7 else np.inf)
            # El valor 9 solo identifica la categoría tardía y nunca se puntúa.
            inputs = fam[0] if label == "copia" else row
            rows.append((*inputs[3:6], t, ideal[i, :, :, 0].mean(-1), label))
    return tuple(
        np.asarray(a, dtype="f" if i < 5 else str) for i, a in enumerate(zip(*rows))
    )


def jobs(split):
    for name, first, n in SPLITS[split]:
        for start in range(first, first + n, BLOCK):
            yield name, start, WORK / split / f"{name}-{start}.npz"


def compute(job):
    from base671 import read_batch

    torch.set_num_threads(1)
    name, start, path = job
    if path.exists():
        raise FileExistsError(path)
    z, q, pos, t, y, k = make(name, start)
    baseline = read_batch(z, q, pos)
    family_id = np.repeat(np.arange(start, start + BLOCK), len(t) // BLOCK)
    np.savez(path, z=z, q=q, pos=pos, t=t, y=y, k=k, old=baseline, family=family_id)
    return path.stem


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("split", choices=SPLITS)
    parser.add_argument("--workers", type=int, default=7)
    args = parser.parse_args()
    (WORK / args.split).mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(args.workers) as pool:
        for result in pool.map(
            compute, [j for j in jobs(args.split) if not j[2].exists()]
        ):
            print(result, flush=True)
