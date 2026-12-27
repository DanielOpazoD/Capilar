"""Intervenciones emparejadas en la misma escena, con una sola manipulación por película."""

import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path

import numpy as np
from banco63 import pool_init
from banco67 import material, signals
from banco68 import Shade
from banco69 import paint
from banco70 import series as scene
from capas66 import save

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1] / "build/r71"
OUT = HERE.parents[2] / "outputs/Capilar-71"
SETS = {
    k: range(2800001 + i * 1000, 2800001 + i * 1000 + n)
    for i, (k, n) in enumerate(
        [
            ("piloto", 6),
            ("entrena", 384),
            ("verifica", 64),
            ("ajuste", 144),
            ("seguridad", 112),
            ("examen", 160),
            ("replica", 160),
        ]
    )
}
TEST = ("examen", "replica")
TRAIN = ("entrena", "verifica")


def series(name, seed):
    rng = np.random.default_rng([seed, 7131])
    other = name == "replica" or name not in TEST and rng.uniform() < 0.42
    scene_name = "replica" if other else "examen"
    for j, (base, h, stage, amp) in enumerate(scene(scene_name, seed)):
        r = dict(
            base,
            key=sha256(f"71/{seed}/{j}".encode()).hexdigest()[:24],
            ceiling=0.0,
            soft=0.0,
            flare=0.0,
            duration=1.0,
        )
        if j < 4:
            if j % 2 == 0:
                # Comparten también el contraste, la cámara, el ruido y la forma temporal.
                law = r["law61"]
                z = r["virtual"]
                mode = rng.choice(["completa", "rebote", "residual"], p=[0.52, 0.28, 0.2])
                if mode == "rebote":
                    r.update(
                        flare=float(rng.uniform(0.015, 0.125)), duration=float(rng.uniform(0.42, 2.5))
                    )
                if mode == "residual":
                    r.update(ceiling=float(rng.uniform(0.008, 0.096)))
                r.update(mode=str(mode))
            else:
                assert law == r["law61"] and z == r["virtual"]
                # Mezclar valores continuos y una cola difícil. No colocar puntos de masa en 89,5 %.
                limit = float(
                    rng.uniform(0.1001, 0.20) if rng.uniform() < 0.61 else rng.uniform(0.1001, 0.112)
                )
                blur = float(rng.uniform(0.012, 0.085)) if rng.uniform() < 0.48 else 0.0
                r.update(case="parada", mode="suave" if blur else "brusca", ceiling=limit, soft=blur)
        elif j == 5:
            r.update(mode="activo", virtual=float(rng.uniform(10.04, 13.5)))
        else:
            r["mode"] = "nulo"
        assert r["wave"]
        yield r, h, stage, amp


def fields(h, r, t):
    if r["case"] in ("nulo", "activo"):
        return signals(h, r, t)
    y, ix, w, d, _ = signals(h, dict(r, case="lento", goal=r["virtual"]), t)
    limit = r["ceiling"]
    if limit:
        smooth = r["soft"]
        if smooth > 0:
            # Empalme C1 en el déficit global, sin invertir el orden de las regiones.
            x = limit + smooth - d
            use = x > 0
            goal = limit + smooth * np.exp(-x[use] / smooth)
            y[use] *= (goal / d[use])[:, None]
        else:
            cut = np.flatnonzero(d < limit)
            if len(cut):
                j = cut[0]
                y[j:] = y[j - 1] + (y[j] - y[j - 1]) * (d[j - 1] - limit) / (d[j - 1] - d[j])
    if r["flare"]:
        # Rebote transitorio de signo contrario tras el T90. Se anula antes del cruce.
        u = np.maximum(0.0, t - r["virtual"]) / r["duration"]
        y -= r["flare"] * (u**2 * np.exp(2 * (1 - u)))[:, None]
    d = y @ np.bincount(ix, weights=w, minlength=13)
    if r["goal"] is None:
        assert d.min() > 0.10
    else:
        # Una cima inmediatamente tras el 90 % puede alterar la interpolación entre dos cuadros.
        i = np.flatnonzero(d <= 0.10 + 1e-10)[0]
        assert abs(t[i] - r["goal"]) < 1 / 30 + 1.0e-6 and np.all(d[t < r["goal"] - 1e-7] > 0.10)
    return y, ix, w, d, r["goal"]


def work(pair):
    name, seed = pair
    home = ROOT / name
    rows = []
    for j, (r, h, stage, amp) in enumerate(series(name, seed)):
        if j == 0:
            pos, _ = material(h, r)
            xy = (pos + 0.5) * [48 / h.rest.shape[1], 80 / h.rest.shape[0]] - 0.5
            h.baseMaps = {}
        camera = Shade(r, h)
        camera.refine = True
        meta = paint(h, r, home / "clips", camera, fields)
        assert camera.n == 300
        t = np.arange(-round(r["start"] * 30), 301) / 30
        d = fields(h, r, t)[3]
        fork = None
        if j in (0, 2):
            prior = d
        if j in (1, 3):
            fork = int(np.flatnonzero(abs(d - prior) > 1e-11)[0])
        rows.append(
            dict(
                seed=seed,
                key=r["key"],
                sha=meta["sha256"],
                case=r["case"],
                T=r["goal"],
                law=r["law61"],
                mode=r["mode"],
                ceiling=r["ceiling"],
                soft=r["soft"],
                flare=r["flare"],
                duration=r["duration"],
                condition=stage,
                pressure=r["pressure"],
                start=r["start"],
                pre=r["start"] - r["pressure"] - 0.46,
                rate=r["rate69"],
                pulse=r["pulse69"],
                amplitude=amp,
                atten=r["atten69"],
                glove=bool(h.glove),
                fingers=h.n,
                fps=30,
                crf=r["crf"],
                auto=r["auto"],
                release=r["release"],
                xy=xy.tolist(),
                fork=fork,
            )
        )
    save(home / f"{seed}.json", rows)
    return seed


def main():
    for name in sys.argv[1:]:
        home = ROOT / name
        (home / "clips").mkdir(parents=True, exist_ok=True)
        todo = [(name, s) for s in SETS[name] if not (home / f"{s}.json").exists()]
        start = time.monotonic()
        with ProcessPoolExecutor(int(os.getenv("NCPU", "13")), initializer=pool_init) as pool:
            for j, _ in enumerate(pool.map(work, todo)):
                if (j + 1) % 24 == 0:
                    print(name, j + 1, round(time.monotonic() - start, 2), flush=True)
        meta = sum([json.loads((home / f"{i}.json").read_text()) for i in SETS[name]], [])
        assert len({r["sha"] for r in meta}) == len(meta) == 6 * len(SETS[name])
        save(ROOT / (name + ".json"), meta)
        print(name, len(meta), round(time.monotonic() - start, 2), flush=True)


if __name__ == "__main__":
    main()
