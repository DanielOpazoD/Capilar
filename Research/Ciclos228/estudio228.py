"""El recorte centrado en la maniobra se usa solo para construir los insumos."""

import numpy as np, cv2 as cv, sys, time
from hashlib import sha256
from rutas228 import PRIOR, ROOT, T, read, write
from prueba222 import cohort, c, camera
from anatomia228 import describe
from concurrent.futures import ProcessPoolExecutor

cv.setNumThreads(1)


def files():
    for part, first, n in [
        ("173/prueba", 13100001, 48),
        ("173/testigo", 13100101, 48),
        ("deriva/reto", 13200001, 48),
        ("estres/reto", 13300001, 96),
    ]:
        for i in range(first, first + n):
            yield T / f"banco/{part}/{i}.json"


def evaluate(job):
    file, dev = job
    i = int(file.stem)
    r = read(file)[i % 2]
    path = file.parent / "clips" / (r["key"] + ".mp4")
    assert sha256(path.read_bytes()).hexdigest() == r["sha"]
    t, x = c.atlas80.decode(path)
    anchor = r["start"]
    idx = (t >= anchor - 1.2 - 0.2 * (i % 4)) & (t <= anchor + 1.4)
    t, x = t[idx], x[idx]
    y = anchor - t[0]
    t = t - t[0]
    out = dict(
        key=r["key"],
        seed=i,
        target=y,
        center=r["xy"][0],
        glove=r["glove"],
        fingers=r["fingers"],
    )
    for name, ts, a in [
        ("normal", t, x),
        ("reverse", t[-1] - t[::-1], x[::-1]),
        ("camera", t, camera(x)),
    ]:
        out[name] = describe(ts, a, dev[name] if dev else None)
    return out


if __name__ == "__main__":
    dev = "--piloto" in sys.argv
    if not dev:
        from sello228 import verify

        verify()
    rows = {r["seed"]: r for r in read(PRIOR / "Desarrollo222.json")} if dev else {}
    todo = list(cohort(True) if dev else files())
    results = []
    with ProcessPoolExecutor(2) as pool:
        while todo:
            ready = [p for p in todo if p.exists()]
            if not ready:
                time.sleep(5)
                continue
            for o in pool.map(evaluate, [(p, rows.get(int(p.stem))) for p in ready]):
                results.append(o)
                if len(results) % 16 == 0:
                    print(len(results), flush=True)
            todo = [p for p in todo if p not in ready]
    write(
        ROOT / ("Piloto228.json" if dev else "Retirada233.json"),
        sorted(results, key=lambda r: r["seed"]),
    )
