"""Factorial por mano. Este módulo solo lo usa el generador, nunca la inferencia."""

import json
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import cv2 as cv
import numpy as np
from simulador338 import BANDS, Branches, fields

B = Path(__file__).resolve().parents[2] / "build/ciclos342"
SETS = {
    "ajuste": range(28201001, 28201241),
    "cal": range(28202001, 28202061),
    "examen": range(28203001, 28203101),
}


def init():
    from banco323 import g, schedule

    g.ROOT, g.FOLDER = B, B / "clips"
    g.setup()
    g.base.schedule = schedule
    g.base.sim.pool_init()
    cv.setNumThreads(1)


def design(seed):
    tag = next(k for k, v in SETS.items() if seed in v)
    i = seed - SETS[tag].start
    band = i % 5
    family = ("origen", "hill")[i // 5 % 2]
    rng = np.random.default_rng([344, seed])
    lo, hi = BANDS[band]
    # Reparto estratificado, con permutación independiente de operador, códec y luz.
    count = len(SETS[tag]) // 10
    slot = np.random.default_rng([345, SETS[tag].start, i % 10]).permutation(count)[
        i // 10
    ]
    T = float(
        np.clip(
            round((lo + (hi - lo) * (slot + rng.uniform(0.1, 0.9)) / count) * 30),
            np.ceil(lo * 30),
            np.ceil(hi * 30) - 1,
        )
        / 30
    )
    limit = [0.18, 0.12, 0.11, 0.105, 0.101][(i // 10 + band * 2) % 5]
    k = int(rng.integers(4))
    crf = int(
        rng.choice(
            [16, 22, 28] if tag == "examen" else [14, 17, 18, 23, 24, 25, 26, 27]
        )
    )
    kind = (
        ("rebote", "gradiente")[(i // 10 + band + i // 5) % 2]
        if tag == "examen"
        else ("rapida", "lenta", "fria")[rng.integers(3)]
    )
    return tag, band, family, T, limit, k, crf, kind


class Light(Branches):
    def __init__(self, *args, kind):
        super().__init__(*args)
        rng = np.random.default_rng([3449, args[3]])
        t = np.maximum(0, (np.arange(len(self.gain)) - self.start) / 30)
        z = rng.uniform(0.75, 1.4)
        tau = rng.uniform(0.34, 0.85) if kind != "lenta" else rng.uniform(1.0, 2.2)
        if kind == "rebote":
            curve = (
                1
                - np.exp(-t / tau)
                + 0.30 * np.exp(-(((t - 2.8) / 0.7) ** 2)) * (t > 0)
            )
        elif kind == "gradiente":
            curve = 1 - np.exp(-np.maximum(t - 0.23, 0) / 1.12)
        else:
            curve = 1 - np.exp(-t / tau)
        color = np.array([-0.02, -0.06, -0.10]) * z + rng.uniform(-0.012, 0.012, 3)
        if kind == "fria":
            color *= -0.7
        self.gain = 1 + curve[:, None] * color
        self.local = kind == "gradiente"
        self.xmap = np.linspace(-0.45, 0.45, self.w)[None, :, None].astype("f")
        self.peak = curve.astype("f")

    def write(self, buf):
        if not self.local:
            return super().write(buf)
        # Ganancia espacial aplicada solo en la versión intervenida.
        a = np.frombuffer(buf, np.uint8).reshape(self.h, self.w, 3)
        self.raw.update(buf)
        i = self.index
        x, y = self.shift[i]
        moved = (
            cv.warpAffine(
                a,
                np.array([[1, 0, x], [0, 1, y]], "f"),
                (self.w, self.h),
                borderMode=cv.BORDER_REPLICATE,
            )
            if i > self.start
            else a
        )
        for name, proc in self.streams.items():
            img = moved
            if name != "movimiento":
                gain = 1 + (self.gain[i].astype("f") - 1) * (1 + self.xmap)
                img = np.clip(np.rint(moved * gain), 0, 255).astype("uint8")
            self.clip[name].append(0.0)
            out = img.tobytes()
            self.feed[name].update(out)
            proc.stdin.write(out)
        self.index += 1
        return len(buf)


def reference(h, r, ys, ix, w):
    # 320 muestras, antes de deformación, cámara, iluminación u operador. Solo supervisión.
    loc, coef, _ = h.layers[h.target]
    ids = np.searchsorted(np.cumsum(w), (np.arange(320) + 0.5) / 320).clip(
        0, len(w) - 1
    )
    rest = h.rest.reshape(-1, 3)[loc[ids], :2]
    a, b, c = coef[:, ids, :2]
    p = ys[:, ix[ids], None] * r["amp"]
    rgb = np.clip(rest + p * (a + p * (b + p * c)), 1e-6, 1)
    return (
        (
            100
            * (
                np.log(rgb[:, :, 1] / rgb[:, :, 0]) - np.log(rest[:, 1] / rest[:, 0])
            ).mean(1)
        )
        .round(5)
        .tolist()
    )


def make(seed):
    import banco69
    from banco323 import g

    dst = B / "meta" / f"{seed}.json"
    if dst.is_file():
        return seed
    tag, band, fam, T, limit, arm, crf, kind = design(seed)
    offset = seed - (seed - SETS[tag].start) % 96
    g.SEEDS = range(offset, offset + 96)
    g.setup()
    b = g.base
    cfg, h, _, _ = next(b.series(b.NAME, seed))
    h.baseMaps = {}
    cfg.update(hand=seed, arm90=arm, tissue81=1.0, exposure81=1.0, crf=crf)
    pos = b.sim.material(h, cfg)[0][0]
    n = round(cfg["start"] * 30)
    assert cfg["wave"] and cfg["fps"] == 30
    t = np.arange(-n, 301) / 30
    rec = []
    for z in ("llega", "detenida", "nula"):
        goal = T if z == "llega" else None
        r = dict(
            cfg,
            goal=goal,
            virtual=T,
            family=fam if z != "nula" else z,
            case="lento" if goal else "parada",
            mode="completa" if goal else "brusca",
            soft=0.0,
            ceiling=limit if z == "detenida" else 0.0,
        )
        if z == "nula":
            r.update(case="nulo", mode="nulo", law61="nulo", arm90=arm | 1)
        v, ix, w, d, _ = fields(h, r, t)
        if goal:
            assert np.flatnonzero(d[n:] <= 0.1 + 1e-8)[0] == round(T * 30)
        elif z == "detenida":
            assert np.min(d) > 0.1 and abs(np.min(d) - limit) < 1e-6
        else:
            assert np.max(abs(d)) < 1e-6
        indices = n + np.rint((0.5 + 0.25 * np.arange(38)) * 30).astype(int)
        clean = reference(h, r, v[indices], ix, w)
        kinds = ["perfil", "movimiento"] if z != "nula" else ["perfil"]
        files = {
            name: B
            / "clips"
            / (sha256(f"{seed}.{j + len(rec)}.344".encode()).hexdigest()[:24] + ".mp4")
            for j, name in enumerate(kinds)
        }
        r["key"] = next(iter(files.values())).stem
        cam = b.sim.Shade(r, h)
        cam.refine = True
        branch = Light(files, h.rest.shape, n, seed, pos, kind=kind)
        with patch.object(
            banco69,
            "subprocess",
            SimpleNamespace(PIPE=subprocess.PIPE, Popen=branch.spawn),
        ):
            meta = b.paint(h, r, B / "clips", cam, fields)
        for name, path in files.items():
            gain = branch.gain[indices] if name == "perfil" else np.ones((38, 3))
            rec.append(
                {
                    "key": path.stem,
                    "seed": seed,
                    "set": tag,
                    "band": band,
                    "family": fam,
                    "law": r["law61"] if fam == "origen" else fam,
                    "case": z,
                    "T": goal,
                    "start": n / 30,
                    "limit": 1 - limit if z == "detenida" else None,
                    "light": kind if name == "perfil" else "base",
                    "arm": b.ARMS[r["arm90"]],
                    "glove": bool(meta["glove"]),
                    "crf": crf,
                    "raw": branch.raw.hexdigest(),
                    "sha": sha256(path.read_bytes()).hexdigest(),
                    "latent": d[indices].round(6).tolist(),
                    "ideal": clean,
                    "lightRGB": (100 * np.log(gain)).round(5).tolist(),
                }
            )
    assert (
        len(rec) == 5
        and rec[0]["raw"] == rec[1]["raw"]
        and rec[2]["raw"] == rec[3]["raw"]
    )
    tmp = dst.with_suffix(".tmp")
    tmp.write_text(json.dumps(rec, allow_nan=False))
    tmp.replace(dst)
    return seed


def main():
    if not __debug__:
        raise ValueError("Se requieren aserciones")
    for sub in ("clips", "meta"):
        (B / sub).mkdir(exist_ok=True, parents=True)
    todo = [s for tag in sys.argv[1:] for s in SETS[tag]]
    with ProcessPoolExecutor(8, initializer=init) as pool:
        for i, f in enumerate(as_completed([pool.submit(make, s) for s in todo]), 1):
            s = f.result()
            if i % 10 == 0:
                print(i, s, flush=True)
    for tag in sys.argv[1:]:
        rows = [
            r for s in SETS[tag] for r in json.loads((B / f"meta/{s}.json").read_text())
        ]
        assert len(rows) == len({r["key"] for r in rows}) == 5 * len(SETS[tag])
        (B / f"{tag}.json").write_text(json.dumps(rows, allow_nan=False))


if __name__ == "__main__":
    main()
