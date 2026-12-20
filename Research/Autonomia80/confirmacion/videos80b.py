"""Confirmación 80B, con sextetos de 74 sin variantes adicionales.

Ejecutar en zsh desde la raíz del repositorio tras generar examen y replica.

    cd Research/Frontera77
    . ./entorno.sh
    ../../build/r63/verificar/.venv/bin/python -Bu ../Autonomia80/confirmacion/videos80b.py

Se publican lotes por semilla tras comprobar los seis SHA-256. Cada manifiesto
agregado se publica al completar las 50 manos de una cámara en orden de semilla.
Se rechazan rutas preexistentes y coincidencias de semillas, claves o hashes
con examen y replica de la ronda 80.
"""

import json
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
from time import monotonic

import banco74 as banco

ROOT = Path(__file__).resolve().parents[3] / "build/r80"
CAMERAS = {"confirmA": "examen", "confirmB": "replica"}
SETS = {"confirmA": range(3640001, 3640051), "confirmB": range(3641001, 3641051)}
SAVE = banco.sim.save


def series(arm, seed):
    return banco.series(CAMERAS[arm], seed)


def publish(file, rows):
    if file.stem.isdecimal():
        assert len(rows) == 6
        for row in rows:
            assert row["seed"] == int(file.stem)
            clip = file.parent / "clips" / (row["key"] + ".mp4")
            assert sha256(clip.read_bytes()).hexdigest() == row["sha"]
    part = file.with_suffix(".part")
    SAVE(part, rows)
    part.replace(file)


def init():
    banco.sim.pool_init()
    banco.sim.ROOT = ROOT
    banco.sim.series = series
    banco.sim.save = publish


def main():
    if not __debug__:
        raise ValueError("Ejecutar sin -O")
    seeds = set().union(*SETS.values())
    assert len(seeds) == 100
    for arm in SETS:
        assert not (ROOT / arm).exists() and not (ROOT / f"{arm}.json").exists()
    keys = set()
    hashes = set()
    for source in ("examen", "replica"):
        for row in json.loads((ROOT / f"{source}.json").read_text()):
            assert row["seed"] not in seeds
            keys.add(row["key"])
            hashes.add(row["sha"])
    for arm in SETS:
        (ROOT / arm / "clips").mkdir(parents=True)
    tic = monotonic()
    with ProcessPoolExecutor(7, initializer=init) as pool:
        jobs = {
            arm: [pool.submit(banco.sim.work, (arm, s)) for s in group]
            for arm, group in SETS.items()
        }
        for arm, tasks in jobs.items():
            rows = []
            for i, task in enumerate(tasks, 1):
                seed = task.result()
                batch = json.loads((ROOT / arm / f"{seed}.json").read_text())
                for r in batch:
                    assert r["key"] not in keys and r["sha"] not in hashes
                    keys.add(r["key"])
                    hashes.add(r["sha"])
                rows.extend(batch)
                if i % 5 == 0 or i == 1:
                    print(arm, i, round(monotonic() - tic, 1), flush=True)
            assert len(rows) == 300
            publish(ROOT / f"{arm}.json", rows)
            print(arm, len(rows), round(monotonic() - tic, 1), flush=True)


if __name__ == "__main__":
    main()
