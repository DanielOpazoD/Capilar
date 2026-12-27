"""Reconstruir solo las etiquetas ideales para auditar seis bancos sintéticos.

Ejecutar después de simular, separado del lector de las observaciones.
Junto a rawXXXXX.npz se genera cleanXXXXX.npy con la misma alineación de
filas, solo tras comprobar igualdad de todos los z, q y pos del bloque.
"""

import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from objetivo608 import family

SERIES = ("nueva", "otrasLuces", "copias", "principal612", "luces612", "copias612")
KINDS = {"principal612": "general", "luces612": "otrasLuces", "copias612": "copias"}


def family602(name, seed):
    """Misma mezcla por semilla que datos602.family, con el objetivo de 608."""
    name = KINDS.get(name, name)
    rng = np.random.default_rng([602, seed])
    camera = rng.random() < 0.56
    shift = rng.random() < 0.33 or name == "dificil"
    if name in ("transferencia", "otrasLuces"):
        return family("602", seed)
    if name in ("alterno", "copias") or (
        name in ("aprende", "valida", "ajusta") and rng.random() < 0.1
    ):
        return family("594", seed)
    return family("596" if camera else "590", seed, shift=shift)


def save_block(path, name, first, count):
    """Comprobar observación a observación sin consultar clases ni predicciones."""
    path = Path(path)
    if name not in SERIES or count <= 0:
        raise ValueError("Serie o tamaño de bloque no válido")
    with np.load(path, allow_pickle=False) as raw:
        inputs = {key: raw[key] for key in ("z", "q", "pos")}
    if any(len(v) != 8 * count or v.dtype != np.float32 for v in inputs.values()):
        raise ValueError(f"Tamaño o tipo inesperado en {path.name}")
    y = np.empty((8 * count, 101, 13, 3), dtype=np.float32)
    for j, seed in enumerate(range(first, first + count)):
        rows, label = family602(name, seed)
        section = slice(j * 8, j * 8 + 8)
        for index, (key, data) in enumerate(inputs.items(), 3):
            obs = np.stack([row[index] for row in rows]).astype(np.float32)
            if not np.array_equal(data[section], obs, equal_nan=True):
                raise ValueError(f"{name} · {path.name} · {seed} · {key} no coincide")
        y[section] = label
    dest = path.with_name("clean" + path.stem[3:] + ".npy")
    with TemporaryDirectory(dir=dest.parent) as tmp:
        local = Path(tmp) / dest.name
        np.save(local, y, allow_pickle=False)
        local.replace(dest)
    return len(y)


def generate(name, workers=3):
    """Usar el plan original de cada banco. No se adjudica una etiqueta a Swift."""
    if name not in SERIES or workers < 1:
        raise ValueError("Serie o paralelismo no válido")
    if name in KINDS:
        from generar612 import BANKS, WORK

        start, count, kind = BANKS[name]
        if KINDS[name] != kind:
            raise ValueError("Generador distinto del plan")
    else:
        from datos602 import WORK
        from repetir607 import TRIALS

        start, count = TRIALS[name]
    dest = WORK / name
    offsets = range(0, count, 128)
    paths = [dest / f"raw{offset:05}.npz" for offset in offsets]
    if sorted(dest.glob("raw*.npz")) != paths:
        raise ValueError(f"Bloques faltantes o inesperados en {dest}")
    with ProcessPoolExecutor(workers) as pool:
        tasks = [
            pool.submit(save_block, path, name, start + j, min(128, count - j))
            for path, j in zip(paths, offsets, strict=True)
        ]
        return sum(task.result() for task in tasks)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("series", nargs="*", help="Por omisión las seis series")
    cli.add_argument("--workers", type=int, default=3)
    opt = cli.parse_args()
    for series in opt.series or SERIES:
        print(
            series, generate(series, opt.workers), "objetivos verificados", flush=True
        )
