"""Medir el error material solo después de calcular la trayectoria desde el vídeo."""

import json
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from banco63 import pool_init
from banco67 import tracking
from banco68 import Shade
from capas66 import save
from inferir67 import run
from reposo69 import GRID, decode, points, segment

from banco71 import HERE, ROOT, SETS, TEST, series
from historico71 import models
from textura71 import SCALE, extract


def follow(path):
    t, x = decode(path)
    seg = segment(t, x)
    if isinstance(seg, str):
        return
    z, q = run(models(), x[seg["ids"]][None])
    spot = points(t, x, seg, z[0], q[0])
    if isinstance(spot, str):
        return
    raw, centers = extract(path, seg, spot, diagnostic=True)
    return seg, spot, centers, raw


def target(name, seed, times):
    r, h, _, _ = next(series(name, seed))
    h.baseMaps = {}
    camera = Shade(r, h)
    camera.refine = True
    assert camera.active
    size = h.depth.shape[::-1]
    for tick in np.unique(np.rint(30 * times).astype(int)):
        assert 0 < tick <= 300
        camera.n = tick - 1
        blank = h.rest.copy()
        camera.compress(blank, tick / 30.0)
        camera.warpAffine(blank, None, size)
    return tracking(h, r, camera, times)[0]


def compare(job):
    name, seed = job
    r = json.loads((ROOT / name / f"{seed}.json").read_text())[0]
    row = follow(ROOT / name / "clips" / (r["key"] + ".mp4"))
    if not row:
        return None
    seg, spot, c, raw = row
    t = GRID[14:] + seg["start"] - r["start"]
    ref = target(name, seed, t)
    valid = ref[:, :, 2] > 0.9
    e = []
    for path in (spot["xy"][14:], c):
        u = (path - ref[:, :, :2]) * SCALE
        d = np.linalg.norm(u, axis=-1)
        # El error de deriva descuenta el sesgo del centro inicial.
        drift = np.linalg.norm(u - u[2:5].mean(0), axis=-1)
        e.append(
            [
                d[valid].mean(),
                d[:, 0][valid[:, 0]].mean(),
                drift[valid].mean(),
                np.quantile(d[valid], 0.9),
            ]
        )
    return np.stack(e).tolist(), float(raw[..., 15].mean())


def report(jobs):
    with ProcessPoolExecutor(3, initializer=pool_init) as pool:
        items = [v for v in pool.map(compare, jobs) if v is not None]
    e = np.array([r[0] for r in items])
    avg = e.mean(0)
    d = e[:, 1] - e[:, 0]
    return dict(
        selected=len(jobs),
        readable=len(items),
        quality=float(np.mean([r[1] for r in items])),
        columns=["error", "centro", "deriva", "p90"],
        prior=avg[0].tolist(),
        texture=avg[1].tolist(),
        improvement=(d < 0).mean(0).tolist(),
        difference=d.mean(0).tolist(),
    )


if __name__ == "__main__":
    if "--piloto" in sys.argv:
        pool_init()
        print(compare(("piloto", SETS["piloto"][0])))
    else:
        from politica71 import checked

        checked()
        save(HERE / "Registro.json", report([(name, i) for name in TEST for i in SETS[name][::3]]))
