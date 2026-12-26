"""Confirmación independiente posterior a 627. Cargar entorno.sh y ejecutar.

CAPILAR_610=mps CAPILAR_616=mps "$P" -Bu banco629.py
Para comprobar entradas y archivos sin inferencia, usar --check.

Prepara únicamente observaciones, referencias hasta 612R y caché 616.
Cada serie se construye en un proceso aparte para aislar sus rutas y semillas.
Luz y tono comparten las mismas familias y se analizan en escenarios separados.
"""

import argparse
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

import banco627
import swift627

WORK = banco627.WORK
LIGHT = (8403000, 2048, "otrasLuces")
PLAN = {
    "general629": (8400000, 1024, "general"),
    "luz629": LIGHT,
    "par629": (8406000, 256, "copias"),
    "tono629": LIGHT,
    "swift629": (85000, 48, "swift"),
}


def _tone():
    start, count, _ = LIGHT
    banco627.check_blocks("luz629", WORK)
    banco627.labels("luz629")
    folder = WORK / "tono629"
    folder.mkdir(parents=True, exist_ok=True)
    for offset in range(0, count, 128):
        name = f"raw{offset:05}.npz"
        with np.load(WORK / "luz629" / name) as raw:
            z, q, pos = (raw[k] for k in ("z", "q", "pos"))
        out = banco627.transform(z, start + offset, min(128, count - offset))
        np.savez(folder / name, z=out, q=q, pos=pos)
    (WORK / "tono629.json").write_bytes((WORK / "luz629.json").read_bytes())


def _child(task):
    """Solo en subprocesos. Los módulos originales conservan sus rutas al importar."""
    import torch

    torch.set_num_threads(1)
    if task == "swift629":
        start, count, _ = PLAN[task]
        swift627.NAME, swift627.START, swift627.COUNT = task, start, count
        swift627.main()
        return
    banco627.PLAN = PLAN
    if task == "prepararLuz629":
        banco627.generate("luz629", workers=1)
        return
    if task == "tono629":
        if not (WORK / "tono629.json").is_file():
            _tone()
        if banco627.labels(task) != banco627.labels("luz629"):
            raise ValueError("Pérdida de correspondencia entre cámaras")
    rows = banco627.generate(task, workers=1)
    banco627.baseline(task, rows, work=WORK, workers=1)
    banco627.cache616(task)


def _run(task):
    env = {
        **os.environ,
        "OMP_NUM_THREADS": "1",
        "MKL_NUM_THREADS": "1",
        "OPENBLAS_NUM_THREADS": "1",
        "VECLIB_MAXIMUM_THREADS": "1",
    }
    with (WORK / f"{task}.log").open("w") as log:
        subprocess.run(
            [sys.executable, "-Bu", str(Path(__file__).resolve()), "--job", task],
            env=env,
            stdout=log,
            stderr=subprocess.STDOUT,
            check=True,
        )


def _verify_raw(name, kind, count, size):
    offsets = [0] if kind == "swift" else range(0, count, 128)
    files = {f"raw{i:05}.npz" for i in offsets}
    if files != {p.name for p in (WORK / name).glob("raw*.npz")}:
        raise ValueError(f"Bloques incompatibles en {name}")
    for i in offsets:
        with np.load(WORK / name / f"raw{i:05}.npz") as raw:
            n = size if kind == "swift" else min(128, count - i) * 8
            shapes = {"z": (n, 121, 21, 3), "q": (n, 121, 21), "pos": (n, 121, 2)}
            if {k: raw[k].shape for k in raw.files} != shapes:
                raise ValueError(f"Dimensiones de señal incompatibles en {name}")
            if kind == "copias":
                for x in raw.values():
                    np.testing.assert_array_equal(x[::8], x[3::8])


def verify():
    """Verifica las entradas y la presencia de las cachés sin abrir predicciones."""
    reserved = set()
    for start, count, _ in (*banco627.PLAN.values(), *swift627.PLAN.values()):
        reserved.update(range(start, start + count))
    fresh = set()
    for name, (start, count, kind) in PLAN.items():
        rows = json.loads((WORK / f"{name}.json").read_bytes())
        groups = {r["grupo"] for r in rows}
        if groups != set(range(start, start + count)) or groups & reserved:
            raise ValueError(f"Perfiles fuera del plan en {name}")
        if name != "tono629":
            if groups & fresh:
                raise ValueError("Familias repetidas")
            fresh.update(groups)
        if kind == "swift":
            if len(rows) != count * 12 + count // 4 or len(
                {r["id"] for r in rows}
            ) != len(rows):
                raise ValueError("Perfiles Swift incompletos")
        elif len(rows) != count * 8 or any(
            r["id"] != f"{start + i // 8}.{i % 8}" or r["grupo"] != start + i // 8
            for i, r in enumerate(rows)
        ):
            raise ValueError(f"Orden incorrecto en {name}")
        _verify_raw(name, kind, count, len(rows))
        for suffix in ("_607.npz", "_indicadores.npz", "_612R.npy", "_616.npz"):
            file = WORK / f"{name}{suffix}"
            if not file.is_file() or file.stat().st_size == 0:
                raise FileNotFoundError(file)
    if (WORK / "tono629.json").read_bytes() != (WORK / "luz629.json").read_bytes():
        raise ValueError("Las cámaras no comparten las referencias")
    start, count, _ = LIGHT
    for offset in range(0, count, 128):
        filename = f"raw{offset:05}.npz"
        with (
            np.load(WORK / "luz629" / filename) as a,
            np.load(WORK / "tono629" / filename) as b,
        ):
            for key in ("q", "pos"):
                np.testing.assert_array_equal(a[key], b[key])
            expected = banco627.transform(
                a["z"], start + offset, min(128, count - offset)
            )
            np.testing.assert_array_equal(expected, b["z"])
    print("Perfiles y familias distintos", len(fresh), flush=True)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    options = cli.add_mutually_exclusive_group()
    options.add_argument("--job", choices=[*PLAN, "prepararLuz629"])
    options.add_argument("--check", action="store_true")
    args = cli.parse_args()
    if args.job:
        _child(args.job)
        return
    if not args.check:
        WORK.mkdir(parents=True, exist_ok=True)
        with ThreadPoolExecutor(5) as pool:
            initial = pool.submit(_run, "prepararLuz629")
            jobs = [pool.submit(_run, k) for k in ("swift629", "general629", "par629")]
            initial.result()
            jobs.extend(pool.submit(_run, k) for k in ("luz629", "tono629"))
            for job in jobs:
                job.result()
    verify()


if __name__ == "__main__":
    main()
