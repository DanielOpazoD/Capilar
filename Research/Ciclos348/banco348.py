"""Intervenciones factoriales en T90, amplitud y desenlace sobre la misma mano."""

import json
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import banco344 as sim
import numpy as np
from simulador338 import fields

HERE = Path(__file__).resolve().parent
B = HERE.parents[1] / "build/ciclos348"
SETS = {
    k: range(28300001 + i * 1000, 28300001 + i * 1000 + n)
    for i, (k, n) in enumerate(
        [("ajuste", 240), ("cal", 60), ("examen", 60), ("replica", 40)], 1
    )
}


def design(seed):
    tag = next(k for k, v in SETS.items() if seed in v)
    test = tag in ("examen", "replica")
    with patch.dict(sim.SETS, {"examen" if test else "ajuste": SETS[tag]}):
        _, band, family, t, limit, arm, crf, kind = sim.design(seed)
    rng = np.random.default_rng([348, seed])
    gap = int(rng.integers(24, 76))
    a = round(30 * t)
    choices = [z for z in (a - gap, a + gap) if 41 <= z <= 289]
    t2 = float(rng.choice(choices)) / 30
    if tag == "replica":
        kind = ("mixta", "inversa")[
            (seed - SETS[tag].start) // 5 % 2 ^ (seed - SETS[tag].start) % 2
        ]
        crf = int(rng.choice([19, 21, 29]))
    amps = (
        (1.0, 3.25)
        if test
        else (float(rng.uniform(0.8, 1.4)), float(rng.uniform(1.95, 3.65)))
    )
    return tag, band, family, t, limit, arm, crf, kind, t2, amps


class Camera(sim.Light):
    def __init__(self, *args, kind):
        super().__init__(*args, kind=kind)
        if kind in ("mixta", "inversa"):
            t = np.maximum(0, (np.arange(len(self.gain)) - self.start) / 30)
            q = np.random.default_rng([34881, args[3]]).uniform(0.75, 1.25)
            if kind == "mixta":
                self.local = True
                self.gain = 1 + q * (
                    (1 - np.exp(-t[:, None] / 0.9)) * [-0.02, -0.062, -0.082]
                    + (1 - np.exp(-np.maximum(t[:, None] - 3.1, 0) / 1.6))
                    * [0.04, 0.072, 0.055]
                )
            else:
                self.gain = 1 + q * (1 - np.exp(-t[:, None] / 2.35)) * [
                    0.013,
                    0.061,
                    0.062,
                ]


def init():
    sim.B = B
    sim.init()


def make(seed):
    import banco69
    from banco323 import g

    out = B / f"meta/{seed}.json"
    if out.exists():
        return
    tag, band, fam, t1, limit, arm, crf, kind, t2, amps = design(seed)
    first = seed - (seed - SETS[tag].start) % 96
    g.SEEDS = range(first, first + 96)
    g.setup()
    b = g.base
    cfg, h, _, _ = next(b.series(b.NAME, seed))
    h.baseMaps = {}
    cfg.update(hand=seed, arm90=arm, exposure81=1.0, crf=crf)
    pos = b.sim.material(h, cfg)[0][0]
    n = round(cfg["start"] * 30)
    assert cfg["wave"] and cfg["fps"] == 30
    t = np.arange(-n, 301) / 30
    rows = []
    for i in range(7):
        stop = i in (4, 5)
        null = i == 6
        goal = t2 if i in (2, 3) else t1
        amp = amps[i % 2] if not null else 1.0
        r = dict(
            cfg,
            goal=None if stop or null else goal,
            virtual=goal,
            tissue81=amp,
            family=fam,
            case="parada" if stop else "lento",
            mode="brusca" if stop else "completa",
            soft=0.0,
            ceiling=limit if stop else 0.0,
        )
        if null:
            r.update(
                case="nulo", mode="nulo", law61="nulo", family="nula", arm90=arm | 1
            )
        _v, _ix, _w, d, _ = fields(h, r, t)
        if stop:
            assert d.min() > 0.10 and abs(d.min() - limit) < 1e-6
        elif null:
            assert np.max(abs(d)) < 1e-6
        else:
            assert np.flatnonzero(d[n:] <= 0.1 + 1e-8)[0] == round(goal * 30)
        key = sha256(f"{seed}.{i}.348".encode()).hexdigest()[:24]
        path = B / "clips" / (key + ".mp4")
        r["key"] = key
        cam = b.sim.Shade(r, h)
        cam.refine = True
        pipe = Camera({"perfil": path}, h.rest.shape, n, seed, pos, kind=kind)
        with patch.object(
            banco69,
            "subprocess",
            SimpleNamespace(PIPE=subprocess.PIPE, Popen=pipe.spawn),
        ):
            obs = b.paint(h, r, B / "clips", cam, fields)
        grid = np.arange(38) * 0.25 + 0.5
        latent = np.interp(grid, t, d)
        rows.append(
            {
                "key": key,
                "seed": seed,
                "slot": i,
                "family": fam,
                "band": band,
                "glove": bool(obs["glove"]),
                "case": "nula" if null else "detenida" if stop else "llega",
                "light": kind,
                "contrast": amp,
                "T": r["goal"],
                "start": n / 30,
                "limit": 1 - limit if stop else None,
                "arm": b.ARMS[r["arm90"]],
                "crf": crf,
                "sha": sha256(path.read_bytes()).hexdigest(),
                "raw": pipe.raw.hexdigest(),
                "latent": latent.round(6).tolist(),
            }
        )
    assert all(rows[i]["latent"] == rows[i + 1]["latent"] for i in (0, 2, 4))
    assert len({r["raw"] for r in rows}) == 7
    tmp = out.with_suffix(".tmp")
    tmp.write_text(json.dumps(rows, allow_nan=False))
    tmp.replace(out)


def records(tag):
    return [
        r for s in SETS[tag] for r in json.loads((B / f"meta/{s}.json").read_text())
    ]


if __name__ == "__main__":
    for sub in ("clips", "meta", "fotos", "base"):
        (B / sub).mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(7, initializer=init) as pool:
        for group in sys.argv[1:]:
            for j, f in enumerate(
                as_completed([pool.submit(make, s) for s in SETS[group]]), 1
            ):
                f.result()
                if j % 10 == 0:
                    print(group, j, flush=True)
