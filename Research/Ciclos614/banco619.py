"""Confirmación de 618 sin selección ni ajuste. Solo prepara entradas y predicciones.

Usar entorno.sh y ejecutar banco619.py. La serie tono619 repite las familias
de luz619 y no suma familias independientes al denominador.
"""

import argparse
import json
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from generar612 import simular

from adversario618 import _observations
from banco618 import WORK, baseline

BANKS = {
    "control619": (6900000, 768, "general"),
    "luz619": (6903000, 768, "otrasLuces"),
}
PLAN = {**BANKS, "tono619": BANKS["luz619"]}


def tone(work, workers):
    start, count, _ = PLAN["tono619"]
    reference = json.loads((work / "luz619.json").read_bytes())
    folder = work / "tono619"
    folder.mkdir(parents=True, exist_ok=True)
    rows = []
    with ProcessPoolExecutor(workers) as pool:
        for offset in range(0, count, 128):
            seeds = range(start + offset, start + min(count, offset + 128))
            batch = list(pool.map(_observations, seeds, chunksize=4))
            rows.extend(r for labels, _ in batch for r in labels)
            raw = {
                k: np.concatenate([obs[k] for _, obs in batch])
                for k in ("z", "q", "pos")
            }
            filename = f"raw{offset:05}.npz"
            with np.load(work / "luz619" / filename) as orig:
                for k in ("q", "pos"):
                    np.testing.assert_array_equal(raw[k], orig[k])
                z = orig["z"]
                np.testing.assert_array_equal(raw["z"][:, :21], z[:, :21])
                if np.array_equal(raw["z"], z):
                    raise ValueError("Falta la adaptación de color")
            np.savez(folder / filename, **raw)
    if rows != reference:
        raise ValueError("La intervención alteró las referencias")
    (work / "tono619.json").write_text(json.dumps(rows, allow_nan=False))


def generate(name, work=WORK, workers=3):
    start, count, kind = PLAN[name]
    label = work / f"{name}.json"
    if not label.is_file():
        if name == "tono619":
            tone(work, workers)
        else:
            simular(name, start, count, kind, work=work, workers=workers)
    rows = json.loads(label.read_bytes())
    if len(rows) != count * 8 or any(
        row["id"] != f"{start + i // 8}.{i % 8}" or row["grupo"] != start + i // 8
        for i, row in enumerate(rows)
    ):
        raise ValueError("Faltan familias o se alteró el orden")
    if name == "tono619" and rows != json.loads((work / "luz619.json").read_bytes()):
        raise ValueError("Familias sin correspondencia")
    return rows


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "series", nargs="*", help="Por omisión se procesan las tres series"
    )
    cli.add_argument("--workers", type=int, default=3)
    args = cli.parse_args()
    names = args.series or PLAN
    for name in names:
        if name not in PLAN:
            cli.error(f"Serie desconocida {name}")
        rows = generate(name, workers=args.workers)
        baseline(name, rows, work=WORK, workers=args.workers)
        from inferir616 import infer

        infer(name)


if __name__ == "__main__":
    main()
