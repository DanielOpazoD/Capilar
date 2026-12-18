"""Réplica secundaria independiente con las reglas ya cerradas."""

import os
import sys
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch

import cv2 as cv
import torch
from inferir67 import load as tracker
from relevo67 import read

import banco68 as bank
from decisiones68 import POLICY, manifest
from evaluar68 import compare, export, summarize
from inferir68 import DEVICE, load, predict
from lector68 import Lector68
from muestras68 import prepare
from optica68 import evaluate
from referencia68 import cases
from reproducir68 import replay

REPS = dict(zip(("otra", "otra_camara", "otro_giro"), bank.TEST, strict=True))
for i, (k, original) in enumerate(REPS.items()):
    start = 2520001 + 1000 * i
    bank.SETS[k] = range(start, start + len(bank.SETS[original]))


def render_pair(job):
    name, seed = job
    original = bank.design
    with patch.object(bank, "design", lambda key, s: original(REPS[key], s)):
        return bank.work((name, seed))


def generate(name):
    dst = bank.ROOT / name
    (dst / "clips").mkdir(parents=True, exist_ok=True)
    todo = [(name, seed) for seed in bank.SETS[name] if not (dst / f"{seed}.json").exists()]
    with ProcessPoolExecutor(int(os.getenv("NCPU", "14")), initializer=bank.pool_init) as pool:
        for i, _ in enumerate(pool.map(render_pair, todo)):
            if i % 24 == 23:
                print(name, i + 1, flush=True)
    bank.collect(name)


def finish():
    rows = sum((read(bank.ROOT / f"{k}-lecturas.json") for k in REPS), [])
    base = sum(
        (
            read(bank.ROOT / f"{k}.json")
            for k in (
                "puente",
                "desarrollo67",
                "historico",
                "entrena",
                "verifica",
                "ajuste",
                "limites",
                *bank.TEST,
                "factores",
                "reloj",
            )
        ),
        [],
    )
    for key in ("seed", "key", "sha"):
        assert not {v[key] for v in rows} & {v[key] for v in base}
    assert len(rows) == 2016 and len({r["seed"] for r in rows}) == 336
    for k in REPS:
        v = read(bank.ROOT / f"{k}-reproduccion.json")
        assert not v["mismatches"] and v["added"] == v["samePrefix"]
    report = dict(
        policySHA=bank.sha(POLICY),
        overall=summarize(rows),
        byBank={k: read(bank.ROOT / f"{k}-rendimiento.json") for k in REPS},
        rawOptics={k: read(bank.ROOT / f"{k}-optica.json") for k in REPS},
        matches={k: read(bank.ROOT / f"{k}-reproduccion.json") for k in REPS},
    )
    bank.save(bank.HERE / "Replica.json", report)
    bank.save(bank.OUT / "Replica.json", report)
    export(bank.OUT / "Replica-68.csv", rows)
    print(report["overall"]["added"], flush=True)


def main():
    assert manifest() == read(POLICY)["sources"]
    cv.setNumThreads(1)
    torch.set_num_threads(2)
    if sys.argv[1] == "resumen":
        finish()
        return
    for k in sys.argv[2:] or REPS:
        assert k in REPS
        if sys.argv[1] == "crear":
            generate(k)
        elif sys.argv[1] == "puntos":
            with ProcessPoolExecutor(int(os.getenv("NPROC", "3"))) as pool:
                prepare(k, [tracker(i) for i in range(3)], pool)
        elif sys.argv[1] == "evaluar":
            cases(k)
            predict(k, load(DEVICE))
            evaluate(k)
            compare(k)
            replay(k, Lector68(), False)
        else:
            raise ValueError("Etapa desconocida")


if __name__ == "__main__":
    main()
