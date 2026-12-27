"""Generador de confirmación sobre manos nuevas y amplitud cruzada."""

import json
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np

import banco344 as sim
from banco344 import B, Light, fields
from serie342 import init, process

SEEDS = range(28204001, 28204041)
META = B / "replica"


def make(seed):
    import banco69
    from banco323 import g

    out = META / f"{seed}.json"
    if out.exists():
        return
    with patch.dict(sim.SETS, {"examen": SEEDS}):
        _, band, fam, T, limit, arm, crf, kind = sim.design(seed)
    g.SEEDS = range(SEEDS.start, SEEDS.start + 96)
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
    for amp in (1.0, 3.25):
        for stop in (False, True):
            r = dict(
                cfg,
                goal=None if stop else T,
                virtual=T,
                tissue81=amp,
                family=fam,
                case="parada" if stop else "lento",
                mode="brusca" if stop else "completa",
                soft=0.0,
                ceiling=limit if stop else 0,
            )
            _, _, _, d, _ = fields(h, r, t)
            if stop:
                assert d.min() > 0.10 and abs(d.min() - limit) < 1e-6
            else:
                assert np.flatnonzero(d[n:] <= 0.1 + 1e-8)[0] == round(T * 30)
            key = sha256(f"{seed}.{len(rows)}.confirmacion346".encode()).hexdigest()[
                :24
            ]
            path = B / "clips" / (key + ".mp4")
            r["key"] = key
            cam = b.sim.Shade(r, h)
            cam.refine = True
            pipe = Light({"perfil": path}, h.rest.shape, n, seed, pos, kind=kind)
            with patch.object(
                banco69,
                "subprocess",
                SimpleNamespace(PIPE=subprocess.PIPE, Popen=pipe.spawn),
            ):
                obs = b.paint(h, r, B / "clips", cam, fields)
            rows.append(
                {
                    "key": key,
                    "seed": seed,
                    "family": fam,
                    "band": band,
                    "glove": bool(obs["glove"]),
                    "case": "detenida" if stop else "llega",
                    "light": kind,
                    "contrast": amp,
                    "T": r["goal"],
                    "start": n / 30,
                    "limit": 1 - limit if stop else None,
                    "arm": b.ARMS[arm],
                    "crf": crf,
                    "sha": sha256(path.read_bytes()).hexdigest(),
                    "raw": pipe.raw.hexdigest(),
                }
            )
    assert len({r["raw"] for r in rows}) == 4
    tmp = out.with_suffix(".tmp")
    tmp.write_text(json.dumps(rows, allow_nan=False))
    tmp.replace(out)


def records():
    return [r for s in SEEDS for r in json.loads((META / f"{s}.json").read_text())]


def obs(job):
    for mode in ("fotos", "base"):
        process((mode, job))


if __name__ == "__main__":
    if sys.argv[1] == "crear":
        META.mkdir(parents=True, exist_ok=True)
        with ProcessPoolExecutor(8, initializer=sim.init) as pool:
            list(pool.map(make, SEEDS))
    else:
        from lector346 import verify

        verify()
        jobs = [(B / "clips" / (r["key"] + ".mp4"), r["sha"]) for r in records()]
        assert len(jobs) == 160
        with ProcessPoolExecutor(10, initializer=init) as pool:
            for i, _ in enumerate(pool.map(obs, jobs), 1):
                if i % 20 == 0:
                    print(i, flush=True)
        verify()
