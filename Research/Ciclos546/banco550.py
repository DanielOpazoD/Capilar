"""Banco nuevo. Mismos generador, calibración y lector."""

import sys
from pathlib import Path
import os
from concurrent.futures import ProcessPoolExecutor

GROUP = os.environ["GROUP550"]
WORK = Path(__file__).resolve().parents[2] / "build/ciclos546" / GROUP
SEEDS = {
    "ondas": range(31094001, 31094033),
    "examen": range(31092001, 31092097),
    "replica": range(31093001, 31093065),
}[GROUP]
if os.environ.get("PREPARE_RENDER") == "1":
    import banco545

    if GROUP == "ondas":
        from ondas549 import coupled

        banco545.bank.curve = coupled(banco545.bank.curve)

    banco545.WORK = WORK
    banco545.bank.ROOT = WORK / "banco"
    banco545.bank.GROUPS = banco545.referencia540.GROUPS = {"examen": SEEDS}
    banco545.referencia540.WORK = WORK
    banco545.referencia540.root = lambda seed: WORK / "banco"
else:
    import extraer545

    if sys.argv[1] == "predict":
        import comparador550

    extraer545.WORK = WORK
    extraer545.SEEDS["test"] = list(SEEDS)
    extraer545.NEW = SEEDS

if __name__ == "__main__":
    if sys.argv[1] == "render":
        import fcntl

        WORK.mkdir(parents=True, exist_ok=True)
        with (WORK / "render.lock").open("a") as lock:
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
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
        import numpy as np

        np.save(WORK / "original.npy", comparador550.run(GROUP))
        import proyeccion545

        proyeccion545.evaluate()
    elif sys.argv[1] == "summary":
        from preparar545 import prepare

        prepare("test")
    else:
        raise ValueError(sys.argv[1])
