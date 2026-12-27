"""Observaciones pareadas en tres cámaras y referencia 641S, sin puntuación."""

import argparse
import json
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

import banco630 as raw
import banco637 as previous
import numpy as np

WORK = Path(__file__).resolve().parents[2] / "build/ciclos644"
CAMERAS = previous.CAMERAS
DEV = {**previous.EXAM, **previous.CONFIRM}
EXAM = {"e649": (10_900_000, 2048), "f649": (11_000_000, 2048)}
CONFIRM = {"g650": (11_100_000, 2048), "h650": (11_200_000, 2048)}
SPLITS = {**DEV, **EXAM, **CONFIRM}
PLAN = {
    split + light: (seed, count, "mixto")
    for split, (seed, count) in SPLITS.items()
    for light in CAMERAS
}


def register():
    from confirmar635 import COUNT, FIRST, SPLIT

    previous.register()
    known = {**raw.SPLITS, SPLIT: (FIRST, COUNT)}
    for split, (seed, n) in SPLITS.items():
        for key, (first, count) in known.items():
            if split == key:
                if (seed, n) != (first, count):
                    raise ValueError("Cambio de partición")
            elif max(seed, first) < min(seed + n, first + count):
                raise ValueError("Solapamiento entre familias")
        known[split] = seed, n
    raw.SPLITS.update(SPLITS)
    raw.PLAN.update(PLAN)


def _source(bank):
    if bank not in PLAN:
        raise ValueError("Banco desconocido")
    return previous.WORK if bank[:4] in DEV else WORK


def rows(bank):
    items = json.loads((_source(bank) / f"{bank}.json").read_bytes())
    start, n, _ = PLAN[bank]
    if len(items) != 8 * n or any(
        row["id"] != f"{start + j // 8}.{j % 8}" or row["grupo"] != start + j // 8
        for j, row in enumerate(items)
    ):
        raise ValueError("Etiquetas fuera de orden o incompletas")
    return items


def blocks(bank, size=192):
    """Entrega z, q y pos sin abrir etiquetas ni predicciones."""
    _source(bank)
    register()
    yield from raw.blocks(bank, size=size, work=WORK)


def cached(bank):
    root = _source(bank)

    def load(key):
        with np.load(root / f"{bank}_{key}.npz", allow_pickle=False) as archive:
            values = dict(archive)
        if not values or any(
            x.ndim == 0 or len(x) != 8 * PLAN[bank][1] for x in values.values()
        ):
            raise ValueError("Caché incompleta")
        return values

    return load("ref625"), load("625"), load("631"), load("638")


def restore(split, workers=8):
    if split not in DEV:
        raise ValueError("Solo se recuperan familias de desarrollo")
    register()
    WORK.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=WORK) as tmp:
        root = Path(tmp)
        raw.generate(split, work=root, workers=workers)
        raw.verify(split, work=root)
        for suffix in (*CAMERAS, "_camara"):
            name = f"{split}{suffix}.json"
            if (root / name).read_bytes() != (previous.WORK / name).read_bytes():
                raise ValueError("Datos históricos incompatibles en " + name)
        for light in CAMERAS:
            cached(split + light)
        for light in CAMERAS:
            bank = split + light
            dest = WORK / bank
            dest.mkdir(exist_ok=True)
            for path in (root / bank).glob("raw*.npz"):
                path.replace(dest / path.name)
    print(split, "observaciones disponibles", flush=True)


def _threads():
    # Ambas importaciones históricas cambian el número de hilos de PyTorch.
    from importlib import import_module

    import torch

    import_module("red604")
    import_module("inferir597")
    torch.set_num_threads(1)


def _reference(bank):
    """Construye características y la referencia congelada sin medir su rendimiento."""
    if _source(bank) != WORK:
        raise ValueError("Desarrollo conserva las cachés históricas")
    import decision641
    import inferir631
    import inferir638
    from evaluar612 import verify

    register()
    _threads()
    raw.reference(bank, work=WORK)
    accumulated = {"631": [], "638": []}
    for batch in blocks(bank):
        for key, net in (("631", inferir631), ("638", inferir638)):
            device = os.getenv("CAPILAR_" + key, "cpu")
            features, _ = net.predict(*batch, device=device, compare=True)
            accumulated[key].append(features)
    for key, parts in accumulated.items():
        joined = {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}
        path = WORK / f"{bank}_{key}.npz"
        tmp = path.with_suffix(".tmp.npz")
        np.savez(tmp, **joined)
        tmp.replace(path)
    value = decision641.candidates(*cached(bank))["641S"]
    verify(rows(bank), value)
    path = WORK / f"{bank}_641S.npy"
    tmp = path.with_suffix(".tmp.npy")
    np.save(tmp, value)
    tmp.replace(path)
    print(bank, "referencia 641S disponible", flush=True)


def prepare(splits, stage, workers):
    if not splits or len(set(splits)) != len(splits) or workers < 1:
        raise ValueError("Particiones repetidas o número de procesos inválido")
    if stage not in ("todo", "datos", "cache", "check"):
        raise ValueError("Fase desconocida")
    register()
    fresh = []
    for split in splits:
        if split in DEV:
            if stage != "todo":
                raise ValueError("Desarrollo solo admite la recuperación de entradas")
            restore(split)
        elif split in EXAM or split in CONFIRM:
            if stage in ("todo", "datos"):
                raw.generate(split, work=WORK, workers=8)
            raw.verify(split, work=WORK)
            fresh.extend(split + light for light in CAMERAS)
        else:
            raise ValueError("Partición desconocida")
    if fresh and stage in ("todo", "cache"):
        with ProcessPoolExecutor(min(workers, len(fresh))) as pool:
            list(pool.map(_reference, fresh))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("partitions", choices=list(SPLITS), nargs="+")
    cli.add_argument(
        "--fase", choices=("todo", "datos", "cache", "check"), default="todo"
    )
    cli.add_argument("--workers", type=int, default=6)
    args = cli.parse_args()
    prepare(args.partitions, args.fase, args.workers)
