"""Banco nuevo. Mismos generador, calibración y lector."""

import sys
from pathlib import Path
import os
from concurrent.futures import ProcessPoolExecutor

WORK = Path(__file__).resolve().parents[2] / "build/huella545/replica"
SEEDS = range(31091001, 31091065)
if os.environ.get("PREPARE_RENDER") == "1":
    import banco545

    banco545.WORK = WORK
    banco545.bank.ROOT = WORK / "banco"
    banco545.bank.GROUPS = banco545.referencia540.GROUPS = {"examen": SEEDS}
    banco545.referencia540.WORK = WORK
    banco545.referencia540.root = lambda seed: WORK / "banco"
else:
    import extraer545

    extraer545.WORK = WORK
    extraer545.SEEDS["test"] = list(SEEDS)
    extraer545.NEW = SEEDS

if __name__ == "__main__":
    if sys.argv[1] == "render":
        banco545.bank.main()
    elif sys.argv[1] == "masks":
        (WORK / "masks").mkdir(exist_ok=True)
        with ProcessPoolExecutor(5, initializer=banco545.bank.renderer) as pool:
            for s in pool.map(banco545.referencia540.reference, SEEDS):
                print(s, flush=True)
    elif sys.argv[1] == "extract":
        (WORK / "data").mkdir(exist_ok=True)
        with ProcessPoolExecutor(5, initializer=extraer545.init) as pool:
            for s in pool.map(extraer545.run, SEEDS):
                print(s, flush=True)
    elif sys.argv[1] == "predict":
        import runpy

        runpy.run_module("congelado545", run_name="__main__")
        import proyeccion545

        proyeccion545.evaluate()
    elif sys.argv[1] == "summary":
        from preparar545 import prepare

        prepare("test")
    else:
        raise ValueError(sys.argv[1])
