"""96 manos nuevas compatibles con el simulador de 544. Nunca cargar durante el ajuste."""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
import banco544
import referencia540

WORK = Path(__file__).resolve().parents[2] / "build/huella545"
SEEDS = range(31090001, 31090097)
bank = banco544.b
bank.ROOT = WORK / "banco"
bank.GROUPS = referencia540.GROUPS = {"examen": SEEDS}
referencia540.WORK = WORK
referencia540.root = lambda seed: bank.ROOT

if __name__ == "__main__":
    if sys.argv[1] == "render":
        bank.main()
    elif sys.argv[1] == "masks":
        (WORK / "masks").mkdir(exist_ok=True)
        with ProcessPoolExecutor(6, initializer=bank.renderer) as pool:
            for s in pool.map(referencia540.reference, SEEDS):
                print(s, flush=True)
    else:
        raise ValueError("render o masks")
