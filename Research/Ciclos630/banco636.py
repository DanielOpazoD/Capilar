"""Nuevas familias para contrastar el consenso sin reutilizar la confirmación 635."""

import argparse
from concurrent.futures import ProcessPoolExecutor

import banco630 as bank

FRESH = {"j636": (9400000, 2048), "k636": (9500000, 2048)}


def register():
    for split, (seed, n) in FRESH.items():
        for b, (first, count) in bank.SPLITS.items():
            if split != b and max(first, seed) < min(first + count, seed + n):
                raise ValueError("Semillas ya usadas")
        bank.SPLITS[split] = seed, n
        for light in bank.CAMERAS:
            bank.PLAN[split + light] = seed, n, "mixto"


def reference(name):
    register()
    bank.reference(name)


def prepare(mode):
    register()
    for split in FRESH:
        if mode == "todo":
            bank.generate(split)
        bank.verify(split)
        if mode != "verificar":
            import torch

            from inferir631 import infer

            torch.set_num_threads(3)
            names = [split + light for light in bank.CAMERAS]
            with ProcessPoolExecutor(3) as pool:
                list(pool.map(reference, names))
            for name in names:
                infer(name)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--fase", choices=["todo", "cache", "verificar"], default="todo")
    prepare(cli.parse_args().fase)
