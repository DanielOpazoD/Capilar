"""Observaciones de desarrollo recuperadas y dos exámenes nuevos, sin puntuación."""

import argparse
import json
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

import banco630 as prior
import numpy as np
from banco636 import FRESH

WORK = Path(__file__).resolve().parents[2] / "build/ciclos637"
CAMERAS = prior.CAMERAS
DEV = {**FRESH, "d630": prior.SPLITS["d630"]}
EXAM = {"e642": (10_000_000, 2048), "f642": (10_100_000, 2048)}
CONFIRM = {"g643": (10_200_000, 2048), "h643": (10_300_000, 2048)}
SPLITS = {**DEV, **EXAM, **CONFIRM}
PLAN = {
    split + camera: (start, count, "mixto")
    for split, (start, count) in SPLITS.items()
    for camera in CAMERAS
}


def register():
    from confirmar635 import COUNT, FIRST, SPLIT

    known = {**prior.SPLITS, SPLIT: (FIRST, COUNT)}
    for split, (seed, n) in SPLITS.items():
        for name, (start, count) in known.items():
            if split == name:
                if (start, count) != (seed, n):
                    raise ValueError("Definición incompatible")
            elif max(start, seed) < min(start + count, seed + n):
                raise ValueError("Familias compartidas")
        known[split] = seed, n
    prior.SPLITS.update(SPLITS)
    prior.PLAN.update(PLAN)


def _source(bank):
    if bank not in PLAN:
        raise ValueError("Banco desconocido")
    return prior.WORK if bank[:4] in DEV else WORK


def rows(bank):
    data = json.loads((_source(bank) / (bank + ".json")).read_bytes())
    start, count, _ = PLAN[bank]
    if len(data) != count * 8 or any(
        row["grupo"] != start + i // 8 or row["id"] != f"{start + i // 8}.{i % 8}"
        for i, row in enumerate(data)
    ):
        raise ValueError("Etiquetas incompletas o desordenadas")
    return data


def blocks(bank, size=192):
    """Entrega (z, q, pos) sin abrir etiquetas ni resultados de otras redes."""
    _source(bank)
    register()
    yield from prior.blocks(bank, size=size, work=WORK)


def cached(bank):
    """Características de 625 y 631 en el orden de las señales."""
    src = _source(bank)

    def data(key):
        with np.load(src / f"{bank}_{key}.npz", allow_pickle=False) as z:
            result = dict(z)
        if not result or any(
            v.ndim == 0 or len(v) != PLAN[bank][1] * 8 for v in result.values()
        ):
            raise ValueError("Caché incompleta")
        return result

    return data("ref625"), data("625"), data("631")


def restore(split, workers=6):
    """Rechaza cualquier discrepancia antes de publicar bloques en desarrollo."""
    if split not in DEV:
        raise ValueError("Se esperaba una partición de desarrollo")
    register()
    WORK.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=WORK) as tmp:
        root = Path(tmp)
        prior.generate(split, work=root, workers=workers)
        prior.verify(split, work=root)
        for suffix in (*CAMERAS, "_camara"):
            name = split + suffix + ".json"
            if (root / name).read_bytes() != (prior.WORK / name).read_bytes():
                raise ValueError("Se modificó " + name)
        for light in CAMERAS:
            bank = split + light
            folder = WORK / bank
            folder.mkdir(exist_ok=True)
            for source in (root / bank).glob("raw*.npz"):
                source.replace(folder / source.name)
            n = 8 * DEV[split][1]
            if sum(len(z) for z, _, _ in blocks(bank)) != n:
                raise ValueError("Observaciones incompletas")
            cached(bank)
    print(split, "observaciones listas", flush=True)


def _reference(bank):
    """Replica 636 en el banco nuevo, sin calcular métricas de desempeño."""
    import decision636
    from evaluar612 import verify
    from inferir631 import predict

    if _source(bank) != WORK:
        raise ValueError("No recalcular referencias históricas")
    register()
    prior.reference(bank, work=WORK)
    device = os.getenv("CAPILAR_631", "cpu")
    parts = [predict(*args, device=device, compare=True)[0] for args in blocks(bank)]
    merged = {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}
    np.savez(WORK / f"{bank}_631.npz", **merged)
    decisions = decision636.candidates(*cached(bank))
    np.testing.assert_allclose(
        decisions["629"], np.load(WORK / f"{bank}_629.npy"), atol=2e-6
    )
    verify(rows(bank), decisions["636"])
    np.save(WORK / f"{bank}_636.npy", decisions["636"])
    print(bank, "referencia 636 disponible", flush=True)


def prepare(split, stage):
    register()
    if split in DEV:
        if stage != "todo":
            raise ValueError("Desarrollo solo admite regenerar las entradas")
        restore(split)
        return
    if split not in EXAM and split not in CONFIRM:
        raise ValueError("Partición desconocida")
    if stage in ("todo", "datos"):
        prior.generate(split, work=WORK, workers=6)
    prior.verify(split, work=WORK)
    if stage in ("todo", "cache"):
        with ProcessPoolExecutor(3) as pool:
            list(pool.map(_reference, [split + k for k in CAMERAS]))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("partitions", choices=list(SPLITS), nargs="+")
    cli.add_argument(
        "--fase", choices=("todo", "datos", "cache", "check"), default="todo"
    )
    args = cli.parse_args()
    for name in args.partitions:
        prepare(name, args.fase)
