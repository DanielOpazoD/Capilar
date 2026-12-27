"""Nueva repetición tras identificar errores en la regresión histórica de 358."""

import sys
from concurrent.futures import ProcessPoolExecutor, as_completed

import banco354 as sim

REPEAT = {"examen": range(28405001, 28405021), "replica": range(28406001, 28406021)}
REPLAY = sim.B / "reserva"


def activate():
    sim.B = REPLAY
    sim.SETS.clear()
    sim.SETS.update(REPEAT)


def init():
    activate()
    sim.init()


def start():
    import capturar354

    capturar354.B = REPLAY
    capturar354.init()


def generate():
    activate()
    for d in ("base", "meta", "fotos", "clips"):
        (sim.B / d).mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(5, initializer=init) as pool:
        for group in REPEAT.values():
            for seed in pool.map(sim.make, group):
                print(seed, flush=True)


def capture():
    import serie342

    import capturar354
    from lector358 import verify

    verify()
    serie342.B = REPLAY
    serie342.SETS = REPEAT
    with ProcessPoolExecutor(11, initializer=start) as pool:
        jobs = []
        for tag in REPEAT:
            for item in serie342.jobs(tag):
                jobs.append(pool.submit(capturar354.process, ("base", item)))
                jobs.append(pool.submit(capturar354.process, ("fotos", item)))
        for j, f in enumerate(as_completed(jobs), 1):
            f.result()
            if j % 80 == 0:
                print(j, flush=True)
    verify()


if __name__ == "__main__":
    if sys.argv[1] == "crear":
        generate()
    elif sys.argv[1] == "leer":
        capture()
    else:
        raise ValueError("Se requiere crear o leer")
