"""Banco pareado con verdades mecánica, óptica y visual separadas."""

import csv
import json
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from hashlib import sha256
from types import SimpleNamespace
from unittest.mock import patch

import cv2 as cv
import numpy as np
from scipy.optimize import brentq

from camara337 import ROOT, Branches

B = ROOT.parents[1] / "build/ciclos336"
CLIPS = B / "clips"
SEEDS = range(28101001, 28101051)
BANDS = ((1.35, 3), (3, 6), (6, 7.5), (7.5, 8), (8, 9.65))


def setup():
    from banco323 import g, schedule

    g.SEEDS, g.ROOT, g.FOLDER = range(SEEDS.start, SEEDS.start + 96), B, CLIPS
    g.setup()
    g.base.schedule = schedule
    g.base.sim.pool_init()
    cv.setNumThreads(1)


def design(seed):
    i = seed - SEEDS.start
    k = i % 5
    j = i // 5
    lo, hi = BANDS[k]
    rng = np.random.default_rng([338, seed])
    # Un T90 distinto dentro de cada décimo del tramo. Idéntico en todas las intervenciones.
    t = round(30 * (lo + (hi - lo) * (j + 0.1 + 0.8 * rng.random()) / 10)) / 30
    t = max(np.ceil(lo * 30) / 30, min(t, (np.ceil(hi * 30) - 1) / 30))
    return k, t, (j + k) % 4, [0.18, 0.12, 0.11, 0.105, 0.101][(j + 2 * k) % 5]


def fields(h, r, t):
    from banco323 import g

    if r["family"] != "hill":
        return g.base.sim.fields(h, r, t)
    # Cinética alternativa con latencias no radiales, velocidad y exponente por zona.
    _, ix, w, _, _ = g.base.sim.fields(
        h,
        dict(
            r, goal=r["virtual"], case="lento", mode="completa", ceiling=0.0, soft=0.0
        ),
        t,
    )
    weights = np.bincount(ix, weights=w, minlength=13)
    rng = np.random.default_rng([3381, r["hand"]])
    scale = rng.uniform(0.78, 1.22, 13)
    power = rng.uniform(1.5, 3.6, 13)
    lag = rng.uniform(0, 0.38, 13)

    def y(time, s):
        return 1 / (
            1
            + (np.maximum(np.asarray(time)[..., None] - lag, 0) / (scale * s)) ** power
        )

    s = brentq(lambda s: float(y(r["virtual"], s) @ weights) - 0.1, 0.001, 80)
    v = y(t, s)
    if r["ceiling"]:
        # Fijar el tejido zona por zona desde el primer instante del límite.
        cut = brentq(
            lambda time: float(y(time, s) @ weights) - r["ceiling"], 0, r["virtual"]
        )
        v[t >= cut] = y(cut, s)
    d = v @ weights
    return v, ix, w, d, r["goal"]


def optical(h, r, curves, ix, w):
    # Intensidad lineal limpia, sin operador ni cámara. Muestreo determinista por peso.
    loc, coeff, _ = h.layers[h.target]
    ids = np.searchsorted(np.cumsum(w), (np.arange(320) + 0.5) / 320).clip(
        0, len(w) - 1
    )
    rest = h.rest.reshape(-1, 3)[loc[ids]]
    a, b, c = coeff[:, ids] * r["tissue81"]

    def signal(level):
        p = level[..., None] * r["amp"]
        rgb = np.clip(rest + p * (a + p * (b + p * c)), 1e-6, 1)
        return np.log(rgb[..., 1] / rgb[..., 0]).mean(-1) * 100

    vals = signal(curves[:, ix[ids]])
    end = float(signal(np.zeros(len(ids))))
    amplitude = float(vals[0] - end)
    if abs(amplitude) < 1e-4:
        return amplitude, None
    hit = np.flatnonzero((vals - end) / amplitude <= 0.1 + 1e-8)
    return amplitude, float(hit[0] / 30) if hit.size else None


def code(seed, slot):
    return sha256(f"capilar/338/{seed}/{slot}".encode()).hexdigest()[:24]


def make(seed):
    import banco69
    from banco323 import g

    out = B / "meta" / f"{seed}.json"
    if out.is_file():
        return seed
    b = g.base
    cfg, h, _, _ = next(b.series(b.NAME, seed))
    h.baseMaps = {}
    k, T, arm, limit = design(seed)
    cfg.update(arm90=arm, exposure81=1.0, hand=seed)
    pos = b.sim.material(h, cfg)[0][0]
    n = round(cfg["start"] * 30)
    t = np.arange(-n, 301) / 30
    rows = []
    for family in ("origen", "hill", "nula"):
        for contrast in (1.0, 3.25) if family != "nula" else (1.0,):
            for stop in (False, True) if family != "nula" else (True,):
                kinds = ["perfil"]
                if family == "hill" and contrast == 1:
                    kinds = ["perfil", "rgb"]
                if family == "origen" and contrast == 1:
                    kinds = ["anterior", "movimiento", "perfil", "altas"]
                r = dict(
                    cfg,
                    goal=None if stop else T,
                    virtual=T,
                    tissue81=contrast,
                    family=family,
                    case="parada" if stop else "lento",
                    mode="brusca" if stop else "completa",
                    soft=0.0,
                    ceiling=limit if stop else 0.0,
                )
                if family == "nula":
                    r.update(
                        case="nulo",
                        mode="nulo",
                        ceiling=0.0,
                        law61="nulo",
                        arm90=arm | 1,
                    )
                curves, ix, w, d, goal = fields(h, r, t)
                if family == "nula":
                    assert np.max(abs(d)) < 1e-6 and goal is None
                elif stop:
                    assert np.min(d) > 0.10 and abs(d.min() - limit) < 1e-6
                else:
                    first = np.flatnonzero(d[n:] <= 0.10 + 1e-8)[0]
                    assert (
                        abs(first / 30 - T) < 1e-6 and abs(d[n + first] - 0.10) < 1e-6
                    )
                amp, ot = optical(h, r, curves[n:], ix, w)
                files = {
                    name: CLIPS / (code(seed, len(rows) + j) + ".mp4")
                    for j, name in enumerate(kinds)
                }
                r["key"] = next(iter(files.values())).stem
                cam = b.sim.Shade(r, h)
                cam.refine = True
                pipe = Branches(files, h.rest.shape, n, seed, pos)
                shim = SimpleNamespace(PIPE=subprocess.PIPE, Popen=pipe.spawn)
                with patch.object(banco69, "subprocess", shim):
                    meta = b.paint(h, r, CLIPS, cam, fields)
                for name, p in files.items():
                    rows.append(
                        {
                            "key": p.stem,
                            "seed": seed,
                            "band": k,
                            "family": family,
                            "contrast": contrast,
                            "camera": name,
                            "T": goal,
                            "start": n / 30,
                            "arm": b.ARMS[r["arm90"]],
                            "glove": bool(meta["glove"]),
                            "crf": int(r["crf"]),
                            "law": r["law61"] if family == "origen" else family,
                            "limit": 1 - limit if stop and family != "nula" else None,
                            "opticalAmplitude": amp,
                            "opticalT": ot,
                            "clipRed": pipe.stats[name],
                            "raw": pipe.raw.hexdigest(),
                            "feed": pipe.feed[name].hexdigest(),
                            "sha": sha256(p.read_bytes()).hexdigest(),
                        }
                    )
    assert len(rows) == 17
    tmp = out.with_suffix(".tmp")
    tmp.write_text(json.dumps(rows, allow_nan=False))
    tmp.replace(out)
    return seed


def generate():
    for d in (CLIPS, B / "meta"):
        d.mkdir(exist_ok=True, parents=True)
    for table in ["Tomas335.csv", "TomasReplica.csv"]:
        with (ROOT.parent / "Ciclos330" / table).open() as f:
            assert not set(SEEDS) & {int(r["seed"]) for r in csv.DictReader(f)}
    with ProcessPoolExecutor(8, initializer=setup) as pool:
        tasks = [pool.submit(make, s) for s in SEEDS]
        for i, f in enumerate(as_completed(tasks), 1):
            print(i, f.result(), flush=True)
    data = [r for s in SEEDS for r in json.loads((B / f"meta/{s}.json").read_text())]
    assert len(data) == len({r["key"] for r in data}) == 850
    assert sum(r["T"] is not None for r in data) == 400
    (B / "manifiesto.json").write_text(json.dumps(data, allow_nan=False))


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Activar aserciones")
    if "--piloto" in sys.argv:
        CLIPS.mkdir(exist_ok=True, parents=True)
        (B / "meta").mkdir(exist_ok=True)
        setup()
        print(make(SEEDS.start))
    else:
        generate()
