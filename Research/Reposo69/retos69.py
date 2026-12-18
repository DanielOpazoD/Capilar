"""Controles contrafactuales independientes de la selección del umbral."""

from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256

import numpy as np
import torch
from banco63 import pool_init
from capas66 import save

from banco69 import HERE, ROOT, SETS, Shade, design, paint, signals
from banco_lectura69 import read
from reposo69 import decode

EXTRA = range(2610001, 2610033)


def smooth(hand, r, t):
    y, ix, w, d, _ = signals(hand, dict(r, case="corto", goal=r["virtual"]), t)
    # La curva se acerca suavemente al 89,5 %, sin quiebre ni banda plana artificial.
    y = 0.105 + 0.895 * y
    d = y @ np.bincount(ix, weights=w, minlength=13)
    assert d.min() > 0.10
    return y, ix, w, d, None


def render(seed):
    folder = ROOT / "suaves"
    folder.mkdir(exist_ok=True)
    if (folder / f"{seed}.json").exists():
        return
    items = []
    pressure = [1.5, 3.0, 5.0, 10.0][seed % 4]
    for j, (cfg, h, _, (_, law, z, _), _) in enumerate(design("camara", seed)):
        if j not in (0, 2):
            continue
        key = sha256(f"69suave/{seed}/{j}".encode()).hexdigest()[:24]
        r = dict(
            cfg,
            fps=30,
            start=pressure + 2.0,
            pressure=pressure,
            key=key,
            case="suave",
            law61=law,
            virtual=z,
            goal=None,
            limit61=0.105,
            rate69=1.0 + seed % 6 / 5,
            pulse69=0.015,
            atten69=1.0,
        )
        cam = Shade(r, h)
        cam.refine = True
        if not hasattr(h, "baseMaps"):
            h.baseMaps = {}
        meta = paint(h, r, folder, cam, smooth)
        items.append(dict(key=key, sha=meta["sha256"]))
    save(folder / f"{seed}.json", items)


def run():
    from capas66 import sha

    from lector69 import Lector69

    torch.set_num_threads(3)
    reader = Lector69()
    events = []

    def test(name, t, x):
        ans = reader.observar(t, x)
        events.append(dict(name=name, reason=ans["reason"], fp=ans["event"] is not None))

    folder = ROOT / "suaves"
    for seed in EXTRA:
        for r in read(folder / f"{seed}.json"):
            path = folder / (r["key"] + ".mp4")
            assert r["sha"] == sha(path)
            test("suave", *decode(path))
    for seed in SETS["estres"]:
        for row in read(ROOT / f"estres/{seed}.json")[0:3:2]:
            t, x = decode(ROOT / f"estres/clips/{row['key']}.mp4")
            start = round(row["start"] * 30)
            test("sin reposo", t[start - 30 :], x[start - 30 :])
            test("video corto", t[: start + 150], x[: start + 150])
            y = x.copy()
            # Repetir la entrada y la salida en mitad de una curva, sin reposo nuevo.
            y[start + 90 : start + 150] = x[start - 30 : start + 30]
            test("recontacto", t, y)
    from collections import Counter

    report = {
        name: dict(
            n=len(items),
            fp=sum(i["fp"] for i in items),
            reasons=dict(Counter(i["reason"] for i in items)),
        )
        for name in sorted({r["name"] for r in events})
        if (items := [e for e in events if e["name"] == name])
    }
    save(HERE / "Retos.json", report)
    print(report)


if __name__ == "__main__":
    import sys

    if "--generar" in sys.argv:
        with ProcessPoolExecutor(3, initializer=pool_init) as pool:
            list(pool.map(render, EXTRA))
    else:
        run()
