"""240 manos inéditas. Los nombres internos se conservan para usar los lectores sellados."""

import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import banco168 as normal
import deriva168 as d
import generar168 as g
import sets168 as s

W = Path(__file__).resolve().parents[3] / "build/ciclos204/banco"
s.C = normal.C = W
s.SETS = normal.SETS = {
    "173": {
        k: range(10900001 + i * 100, 10900049 + i * 100)
        for i, k in enumerate(("prueba", "testigo"))
    }
}
d.ROOT = W / "deriva"
d.FOLDER = d.ROOT / "reto"
d.SEEDS = range(11000001, 11000049)
d.SETS = {"prueba": d.SEEDS[:24], "testigo": d.SEEDS[24:]}
g.ROOT = W / "estres"
g.FOLDER = g.ROOT / "reto"
g.SEEDS = range(11100001, 11100097)


# 5 + 5 + 2 procesos para dejar núcleos disponibles al seguimiento.
normal.ProcessPoolExecutor = lambda n, **kw: ProcessPoolExecutor(5, **kw)
d.ProcessPoolExecutor = lambda n, **kw: ProcessPoolExecutor(2, **kw)


def init():
    g.setup()
    g.base.init()
    import capturar82

    assert g.base.sim.ROOT == capturar82.HOME == g.ROOT


def stress():
    for path in (g.FOLDER / "clips", g.ROOT / "raw", g.ROOT / "audit"):
        path.mkdir(exist_ok=True, parents=True)
    with ProcessPoolExecutor(5, initializer=init) as pool:
        tasks = [pool.submit(g.work, seed) for seed in g.SEEDS]
        for i, f in enumerate(as_completed(tasks), 1):
            print(i, f.result(), flush=True)


if __name__ == "__main__":
    assert __debug__
    {"173": normal.main, "deriva": d.main, "estres": stress}[sys.argv[1]]()
