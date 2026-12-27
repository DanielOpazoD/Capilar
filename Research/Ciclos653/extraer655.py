"""Extraer las 58 columnas físicas, sin etiquetas, referencias ni resultados."""

import argparse
from time import perf_counter

import numpy as np

import banco653
from fisica655 import WIDTH, extract


def save(bank):
    n = banco653.PLAN[bank][1] * 8
    dst = banco653.WORK / (bank + "_fisica.npy")
    data = np.empty((n, WIDTH), dtype=float)
    i = 0
    started = perf_counter()
    for z, q, pos in banco653.blocks(bank, size=128):
        data[i : i + len(z)] = extract(z, q, pos)
        i += len(z)
    if i != n or not np.isfinite(data).all():
        raise ValueError("Extracción física incompleta")
    tmp = dst.with_suffix(".tmp.npy")
    np.save(tmp, data, allow_pickle=False)
    tmp.replace(dst)
    print(bank, data.shape, f"{perf_counter() - started:.2f} s", flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "series", nargs="*", help="Particiones o bancos. Por omisión, todos"
    )
    args = cli.parse_args()
    for key in args.series or banco653.SPLITS:
        if key in banco653.PLAN:
            save(key)
        elif key in banco653.SPLITS:
            for camera in banco653.CAMERAS:
                save(key + camera)
        else:
            cli.error(f"Serie desconocida {key}")
