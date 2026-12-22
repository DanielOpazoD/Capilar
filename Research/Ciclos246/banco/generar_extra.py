"""Confirmación adicional independiente. No modifica el examen primario."""

from concurrent.futures import ProcessPoolExecutor, as_completed

from generar import W, g, init

HOME = W.parent / "confirmacion"
ROOT = HOME / "banco"
g.ROOT = ROOT / "estres"
g.FOLDER = g.ROOT / "reto"
g.SEEDS = range(16400001, 16400049)


if __name__ == "__main__":
    for path in (g.FOLDER / "clips", g.ROOT / "raw", g.ROOT / "audit"):
        path.mkdir(exist_ok=True, parents=True)
    with ProcessPoolExecutor(11, initializer=init) as pool:
        tasks = [pool.submit(g.work, s) for s in g.SEEDS]
        for i, f in enumerate(as_completed(tasks), 1):
            print(i, f.result(), flush=True)
