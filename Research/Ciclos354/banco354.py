"""Por identidad, cuatro trayectorias y cuatro iluminaciones con RGB de origen común."""

import json
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import banco344 as parent
import cv2 as cv
import numpy as np
from scipy.optimize import brentq
from simulador338 import BANDS, Branches, fields

HERE = Path(__file__).resolve().parent
B = HERE.parents[1] / "build/ciclos354"
SETS = {
    g: range(28400001 + i * 1000, 28400001 + i * 1000 + n)
    for i, (g, n) in enumerate(
        [("ajuste", 40), ("cal", 20), ("examen", 40), ("replica", 20)], 1
    )
}
LIGHTS = ("estable", "inversa", "descenso", "rebote")


def design(seed):
    tag = next(k for k, v in SETS.items() if seed in v)
    j = seed - SETS[tag].start
    rng = np.random.default_rng([354, seed])
    band = j % 5
    family = "doble" if tag == "replica" else ("origen", "hill")[j // 5 % 2]
    lo, hi = BANDS[band]
    t1 = int(rng.integers(np.ceil(30 * lo), np.ceil(30 * hi)))
    t2 = int(rng.choice([i for i in range(180, 288) if abs(i - t1) >= 21]))
    limit = [0.18, 0.12, 0.11, 0.105, 0.101][(band * 2 + j // 5) % 5]
    arm = int(rng.integers(4))
    amp = float(
        rng.uniform(0.94, 1.45)
        if (j // 10 + band + j // 5 % 2) % 2 == 0
        else rng.uniform(2.15, 3.4)
    )
    crf = int(
        rng.choice(
            {
                "ajuste": [15, 18, 22, 26],
                "cal": [15, 18, 22, 26],
                "examen": [16, 21, 25],
                "replica": [20, 28],
            }[tag]
        )
    )
    return (
        tag,
        band,
        family,
        t1 / 30,
        t2 / 30,
        limit,
        arm,
        amp,
        crf,
        int(rng.integers(2)),
    )


def curve(h, r, t):
    if r["family"] != "doble":
        return fields(h, r, t)
    _, ix, w, _, _ = fields(
        h,
        dict(
            r,
            family="origen",
            goal=r["virtual"],
            case="lento",
            mode="completa",
            ceiling=0,
        ),
        t,
    )
    weights = np.bincount(ix, weights=w, minlength=13)
    rng = np.random.default_rng([3541, r["hand"]])
    fast = rng.uniform(0.34, 0.70, 13)
    lag = rng.uniform(0.05, 0.48, 13)
    scale = rng.uniform(0.78, 1.22, 13)

    def residual(time, s):
        u = np.maximum(np.asarray(time)[..., None] - lag, 0) / (scale * s)
        return fast * np.exp(-3 * u) + (1 - fast) * np.exp(-0.72 * u)

    c = brentq(lambda s: float(residual(r["virtual"], s) @ weights) - 0.1, 0.01, 100)
    v = residual(t, c)
    if r["ceiling"]:
        cut = brentq(
            lambda x: float(residual(x, c) @ weights) - r["ceiling"], 0, r["virtual"]
        )
        v[t >= cut] = residual(cut, c)
    return v, ix, w, v @ weights, r["goal"]


class Camera(Branches):
    def __init__(self, *args, tag):
        super().__init__(*args)
        rng = np.random.default_rng([3542, args[3]])
        t = np.maximum(0, (np.arange(len(self.gain)) - self.start) / 30)
        tau = rng.uniform(0.65, 2.45)
        q = rng.uniform(0.75, 1.3)
        if tag == "replica":
            t = np.maximum(t - 0.33, 0)
            self.shift *= 1.35
            q *= 1.1
        speed = 1 - np.exp(-t / tau)
        rebound = (
            1 - np.exp(-t / 0.66) - 1.27 * (1 - np.exp(-np.maximum(t - 2.6, 0) / 1.45))
        )
        a = np.array([0.013, 0.061, 0.076]) * q
        self.delta = {
            "estable": np.zeros_like(self.gain),
            "inversa": speed[:, None] * a,
            "descenso": -speed[:, None] * a,
            "rebote": -rebound[:, None] * a,
        }
        self.spatial = tag == "replica"
        self.ramp = np.linspace(0.64, 1.36, self.w, dtype="f")[None, :, None]
        self.table = {
            k: np.rint((1 + v[:, None, :]) * np.arange(256)[None, :, None])
            .clip(0, 255)
            .astype("uint8")
            for k, v in self.delta.items()
        }

    def write(self, buf):
        self.raw.update(buf)
        a = np.frombuffer(buf, np.uint8).reshape(self.h, self.w, 3)
        i = self.index
        x, y = self.shift[i]
        if i > self.start:
            a = cv.warpAffine(
                a,
                np.array([[1, 0, x], [0, 1, y]], "f"),
                (self.w, self.h),
                borderMode=cv.BORDER_REPLICATE,
            )
        for name, p in self.streams.items():
            z = a
            if i > self.start and name != "estable":
                if self.spatial:
                    z = (
                        np.rint(a * (1 + self.ramp * self.delta[name][i].astype("f")))
                        .clip(0, 255)
                        .astype("uint8")
                    )
                else:
                    z = cv.LUT(a, self.table[name][i, :, None])
            rgb = z.tobytes()
            self.feed[name].update(rgb)
            p.stdin.write(rgb)
            self.clip[name].append(0.0)
        self.index += 1
        return len(buf)


def init():
    parent.B = B
    parent.init()


def make(seed):
    import banco69
    from banco323 import g

    out = B / f"meta/{seed}.json"
    if out.is_file():
        return seed
    tag, band, fam, t1, t2, limit, arm, amp, crf, match = design(seed)
    first = SETS[tag].start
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
    for j, goal in enumerate([t1, t2, [t1, t2][match], t1]):
        stop = j == 2
        null = j == 3
        r = dict(
            cfg,
            goal=goal if j < 2 else None,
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
        _, _, _, d, _ = curve(h, r, t)
        if stop:
            assert abs(d.min() - limit) < 1e-6
        elif null:
            assert np.max(abs(d)) < 1e-6
        else:
            assert np.flatnonzero(d[n:] <= 0.1 + 1e-8)[0] == round(goal * 30)
        paths = {
            k: B
            / "clips"
            / (sha256(f"{seed}.{j}.{k}.354".encode()).hexdigest()[:24] + ".mp4")
            for k in LIGHTS
        }
        r["key"] = paths["estable"].stem
        pipe = Camera(paths, h.rest.shape, n, seed, pos, tag=tag)
        cam = b.sim.Shade(r, h)
        cam.refine = True
        with patch.object(
            banco69,
            "subprocess",
            SimpleNamespace(PIPE=subprocess.PIPE, Popen=pipe.spawn),
        ):
            obs = b.paint(h, r, B / "clips", cam, curve)
        grid = np.arange(38) * 0.25 + 0.5
        for k, path in paths.items():
            rows.append(
                {
                    "key": path.stem,
                    "seed": seed,
                    "slot": j,
                    "match": match,
                    "band": band,
                    "family": fam,
                    "light": k,
                    "crf": crf,
                    "contrast": amp,
                    "glove": bool(obs["glove"]),
                    "start": n / 30,
                    "T": r["goal"],
                    "limit": 1 - limit if stop else None,
                    "case": "nula" if null else "detenida" if stop else "llega",
                    "raw": pipe.raw.hexdigest(),
                    "feed": pipe.feed[k].hexdigest(),
                    "sha": sha256(path.read_bytes()).hexdigest(),
                    "latent": np.interp(grid, t, d).round(7).tolist(),
                }
            )
    assert len({r["raw"] for r in rows}) == 4
    tmp = out.with_suffix(".tmp")
    tmp.write_text(json.dumps(rows, allow_nan=False))
    tmp.replace(out)
    return seed


def records(tag):
    return [
        r
        for seed in SETS[tag]
        for r in json.loads((B / f"meta/{seed}.json").read_text())
    ]


if __name__ == "__main__":
    for sub in ("meta", "clips", "base", "fotos"):
        (B / sub).mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(5, initializer=init) as pool:
        for tag in sys.argv[1:]:
            for i, s in enumerate(pool.map(make, SETS[tag]), 1):
                print(tag, i, s, flush=True)
