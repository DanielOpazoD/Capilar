"""Panel suplementario de 64 manos con el mismo generador de ambos paneles ordinarios."""

import os
import sys
from concurrent.futures import ProcessPoolExecutor

os.environ["SERIE"] = "control"
import banco555 as b  # noqa: E402

WORK = b.B / "respaldo"
bank = b.bank
design = b.design
bank.ROOT = WORK / "banco"
SEEDS = range(31100001, 31100065)
bank.GROUPS = b.referencia540.GROUPS = {"examen": SEEDS}
b.referencia540.WORK = WORK

if __name__ == "__main__":
    if sys.argv[1] == "render":
        bank.main()
    elif sys.argv[1] == "masks":
        from propiedad555 import reference

        (WORK / "masks").mkdir(exist_ok=True)
        with ProcessPoolExecutor(
            int(os.getenv("MASKS", "3")), initializer=bank.renderer
        ) as pool:
            for s in pool.map(reference, SEEDS):
                print(s, flush=True)
