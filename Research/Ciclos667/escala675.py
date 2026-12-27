"""Variar solo la amplitud del campo de luz. El lector desconoce los pares."""

import argparse
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import torch
from banco630 import _simulate, field

from banco671 import WORK
from evaluar671 import table

FIRST, COUNT = 18300000, 512
LEVELS = (0.0, 0.2, 0.45, 0.75)


def expose(z, gain, amplitude, level):
    data = z.copy()
    if level:
        data[:, 20:] += gain * (level / amplitude)
    return data


def calculate(start):
    from base671 import read_batch

    torch.set_num_threads(1)
    inputs, families = [], []
    for seed in range(start, start + 16):
        rows, _, obs, _, drift = _simulate((FIRST, seed))
        gain, meta = field(seed)
        scale = meta["escala"]
        z = obs["z"]
        if not np.array_equal(expose(z, gain, scale, scale), drift):
            raise ValueError("La exposición histórica no se reproduce")
        if (
            len(rows) != 8
            or not (0 < rows[0]["verdad"] <= 8)
            or any(row["verdad"] is not None for row in rows[1:])
            or rows[7]["caso"] != "pendiente"
        ):
            raise ValueError("Composición inesperada")
        families.append((seed, rows[0]["origen"], rows[0]["verdad"], meta["perfil"]))
        for level in LEVELS:
            inputs.append((expose(z, gain, scale, level), obs["q"], obs["pos"]))
    observations = [np.concatenate(xs) for xs in zip(*inputs, strict=True)]
    admitted = np.isfinite(read_batch(*observations)).reshape(16, len(LEVELS), 8)
    return families, admitted


def measures(a):
    base = a[:, 0, 0]
    for i, level in enumerate(LEVELS):
        take = a[:, i, 0]
        reach = a[:, i, 1:7]
        past = a[:, i, 7]
        yield {
            "escala": level,
            "familias": len(base),
            "cifras": int(take.sum()),
            "perdidas": int((base & ~take).sum()),
            "ganadas": int((take & ~base).sum()),
            "controles": int(reach.size),
            "fp": int(reach.sum()),
            "fpNuevos": int((reach & ~a[:, 0, 1:7]).sum()),
            "fpRetirados": int((~reach & a[:, 0, 1:7]).sum()),
            "anticipadas": int(past.sum()),
            "anticipadasNuevas": int((past & ~a[:, 0, 7]).sum()),
            "anticipadasRetiradas": int((~past & a[:, 0, 7]).sum()),
            "ganadasDesdePasoPrevio": int((take & ~a[:, max(0, i - 1), 0]).sum()),
        }


def changes(f, origin, profiles, a):
    """Contar una sola vez cada control que se activa por primera vez con deriva."""
    from datos602 import generate

    masks = a[:, :, 1:7]
    for i, k in np.argwhere(masks[:, 1:].any(1) & ~masks[:, 0]):
        rows, _ = generate((origin[i], int(f[i])))
        yield {
            "familia": int(f[i]),
            "origen": origin[i],
            "perfil": profiles[i],
            "control": rows[k + 1]["caso"],
            **{
                f"escala_{level}": int(masks[i, j, k]) for j, level in enumerate(LEVELS)
            },
        }


def run(workers):
    with ProcessPoolExecutor(workers) as pool:
        records = list(pool.map(calculate, range(FIRST, FIRST + COUNT, 16)))
    families = [row for block, _ in records for row in block]
    f, origin, t, profiles = map(np.array, zip(*families, strict=True))
    a = np.concatenate([arr for _, arr in records])
    if not np.array_equal(f, np.arange(FIRST, FIRST + COUNT)) or a.shape != (
        COUNT,
        4,
        8,
    ):
        raise ValueError("Ensayo incompleto")
    np.savez(WORK / "escala675.npz", f=f, origin=origin, t=t, profiles=profiles, mask=a)
    masks = {"total": t > 0, "6a8": t >= 6, "7.5a8": t >= 7.5}
    for column in [origin, profiles]:
        masks.update({k: column == k for k in np.unique(column)})
    results = []
    for name, sel in masks.items():
        block = a[sel]
        reversals = int((block[:, 1:, 0] & ~block[:, :-1, 0]).any(1).sum())
        for row in measures(block):
            results.append({"grupo": name, **row, "familiasConAlgunAscenso": reversals})
    table(WORK / "Escala675.csv", results)
    table(WORK / "Controles675.csv", list(changes(f, origin, profiles, a)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=8)
    run(parser.parse_args().workers)
