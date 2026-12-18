"""Regenerar dos variantes por cruce con manos de prueba fijadas de antemano."""

import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from banco63 import pool_init
from banco68 import Shade
from banco69 import paint
from banco72 import fields
from capas66 import save

from banco74 import COHORTS, HOME, TEST, series

OUT = HOME / "gemelos"


def sample():
    # 48 manos mixtas, 16 del banco de lentos. Independiente del resultado de lectura.
    for group, n in (("mixto", 24), ("lento", 8)):
        for i, name in enumerate(TEST):
            first = COHORTS[group][0] + 1000 * i
            for j in range(n):
                yield group, name, first + 3 * j


def paint_pair(task):
    group, name, seed = task
    dst = OUT / f"{seed}.json"
    if dst.exists():
        return
    rows = []
    for j, (r, h, _, _) in enumerate(series(name, seed)):
        if j not in (0, 2):
            continue
        if j == 0:
            h.baseMaps = {}
        # El T90 de la zona comprimida se conserva cuadro a cuadro hasta el umbral.
        a = dict(r, flare=0.0 if r["flare"] else 0.08, duration=1.35)
        b = dict(r, amp=0.64 * r["amp"])
        t = np.arange(-round(r["start"] * 30), 301) / 30
        d, e, u = [fields(h, c, t)[3] for c in (r, a, b)]
        t90 = r["goal"]
        assert np.array_equal(d[t <= t90], e[t <= t90]) and np.any(d != e)
        assert np.array_equal(d, u) and r["amp"] > 0
        info = dict(
            group=group,
            name=name,
            seed=seed,
            key=r["key"],
            T=t90,
            mode=r["mode"],
            start=r["start"],
            bounce=r["flare"],
            altered=a["flare"],
        )
        for lab, c in (("rebote", a), ("debil", b)):
            camera = Shade(c, h)
            camera.refine = True
            meta = paint(h, c, OUT / lab, camera, fields)
            info[lab] = meta["sha256"]
        rows.append(info)
    assert len(rows) == 2
    save(dst, rows)


if __name__ == "__main__":
    for lab in ("rebote", "debil"):
        (OUT / lab).mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(
        int(os.getenv("WORKERS", "2")), initializer=pool_init
    ) as pool:
        for i, _ in enumerate(pool.map(paint_pair, sample())):
            if i % 8 == 7:
                print(i + 1, flush=True)
