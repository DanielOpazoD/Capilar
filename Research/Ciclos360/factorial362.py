"""Misma mano y objetivo, intervención independiente de luz, cámara, cinética y CRF."""

import json
import subprocess
from hashlib import sha256
from itertools import product
from types import SimpleNamespace
from unittest.mock import patch

import cv2 as cv
import numpy as np
from banco354 import Camera, curve

from banco360 import SETS, B

LEVELS = (("estable", "descenso"), (0, 1), (18, 28))
FACTORS = tuple(product(*LEVELS))


class Branch(Camera):
    def __enter__(self):
        try:
            for name, path in self.paths.items():
                args = list(self.cmd[:-1])
                args[args.index("-crf") + 1] = str(name[-1])
                self.streams[name] = self.stack.enter_context(
                    subprocess.Popen([*args, str(path)], stdin=subprocess.PIPE)
                )
            return self
        except BaseException:
            self.stack.close()
            raise

    def write(self, buf):
        self.raw.update(buf)
        a = np.frombuffer(buf, np.uint8).reshape(self.h, self.w, 3)
        i = self.index
        # La primera condición retiene el movimiento propio de la representación.
        x, y = self.shift[i] * 1.5
        b = (
            cv.warpAffine(
                a,
                np.array([[1, 0, x], [0, 1, y]], "f"),
                (self.w, self.h),
                borderMode=cv.BORDER_REPLICATE,
            )
            if i > self.start
            else a
        )
        for motion, rgb in enumerate((a, b)):
            for light in LEVELS[0]:
                v = (
                    rgb
                    if light == "estable" or i <= self.start
                    else cv.LUT(rgb, self.table[light][i, :, None])
                )
                data = v.tobytes()
                for crf in self.rates:
                    k = light, motion, crf
                    if k not in self.streams:
                        continue
                    self.feed[k].update(data)
                    self.streams[k].stdin.write(data)
                    self.clip[k].append(0.0)
        self.index += 1
        return len(buf)


def create(seed):
    import banco69
    from banco323 import g

    out = B / f"meta/{seed}.json"
    if out.is_file():
        return seed
    stress = seed in SETS["estres"]
    first = SETS["estres"].start if stress else SETS["factor"].start
    j = seed - first
    if stress:
        first += 50 * (j // 50)
    g.SEEDS = range(first, first + 96)
    g.setup()
    b = g.base
    cfg, h, _, _ = next(b.series(b.NAME, seed))
    h.baseMaps = {}
    cfg.update(hand=seed, arm90=j % 4, exposure81=1.0, crf=18)
    pos = b.sim.material(h, cfg)[0][0]
    n = round(cfg["start"] * 30)
    assert cfg["wave"] and cfg["fps"] == 30
    t = np.arange(-n, 301) / 30
    amp = (1.1, 2.65)[(j // 2 + j) % 2]
    goal = (6.2, 6.8, 7.4, 7.8, 8.4, 9.1)[j % 6]
    limit = (0.12, 0.105, 0.101)[(j // 2 + j // 6) % 3]
    factors = FACTORS
    families = ("hill", "doble")
    if stress:
        rng = np.random.default_rng([362, seed])
        families = (("origen", "hill", "doble")[j % 3],)
        goal = int(rng.integers(180, 240) if j < 50 else rng.integers(240, 290)) / 30
        limit = (0.18, 0.12, 0.11, 0.105, 0.101)[j % 5]
        amp = float(rng.uniform(1, 3.25))
        factors = (
            ("descenso", int(rng.integers(2)), int(rng.choice([17, 22, 25, 28]))),
        )
    rows = []
    for family, stop in product(families, (False, True)):
        r = dict(
            cfg,
            goal=None if stop else goal,
            virtual=goal,
            tissue81=amp,
            family=family,
            case="parada" if stop else "lento",
            mode="brusca" if stop else "completa",
            soft=0.0,
            ceiling=limit if stop else 0.0,
        )
        _, _, _, d, _ = curve(h, r, t)
        if stop:
            assert abs(d.min() - limit) < 1e-6
        else:
            assert np.flatnonzero(d[n:] <= 0.1 + 1e-8)[0] == round(goal * 30)
        paths = {
            k: B
            / "clips"
            / (
                sha256(f"362.{seed}.{family}.{stop}.{k}".encode()).hexdigest()[:24]
                + ".mp4"
            )
            for k in factors
        }
        r["key"] = paths[factors[0]].stem
        pipe = Branch(paths, h.rest.shape, n, seed, pos, tag="examen")
        pipe.rates = sorted({k[-1] for k in factors})
        cam = b.sim.Shade(r, h)
        cam.refine = True
        with patch.object(
            banco69,
            "subprocess",
            SimpleNamespace(PIPE=subprocess.PIPE, Popen=pipe.spawn),
        ):
            obs = b.paint(h, r, B / "clips", cam, curve)
        for k, path in paths.items():
            light, motion, crf = k
            rows.append(
                {
                    "key": path.stem,
                    "seed": seed,
                    "slot": int(stop),
                    "match": 0,
                    "band": 2 + int(goal >= 7.5) + int(goal >= 8),
                    "family": family,
                    "light": light,
                    "motion": motion,
                    "crf": crf,
                    "contrast": amp,
                    "glove": bool(obs["glove"]),
                    "start": n / 30,
                    "T": r["goal"],
                    "limit": 1 - limit if stop else None,
                    "case": "detenida" if stop else "llega",
                    "raw": pipe.raw.hexdigest(),
                    "feed": pipe.feed[k].hexdigest(),
                    "sha": sha256(path.read_bytes()).hexdigest(),
                    "latent": np.interp(0.5 + 0.25 * np.arange(38), t, d)
                    .round(7)
                    .tolist(),
                }
            )
    assert len(rows) == (2 if stress else 32) and len({r["raw"] for r in rows}) == (
        2 if stress else 4
    )
    tmp = out.with_suffix(".tmp")
    tmp.write_text(json.dumps(rows, allow_nan=False))
    tmp.replace(out)
    return seed
