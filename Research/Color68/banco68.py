"""Pares de color en el mismo tejido y factorial de cuatro causas ópticas."""

import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch

import numpy as np
from banco63 import decide, pool_init, read, visit
from banco67 import config, series, signals, tracking
from capas66 import decode, samples, save, scene, sha
from motor65 import Mechanics, render

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1] / "build/r68"
OUT = HERE.parents[2] / "outputs/Capilar-68"
TRAIN = ("entrena", "verifica")
TEST = ("examen", "camara", "desafio")
SETS = {
    k: range(2500001 + i * 1000, 2500001 + i * 1000 + n)
    for i, (k, n) in enumerate(
        [
            ("piloto", 4),
            ("entrena", 672),
            ("verifica", 80),
            ("ajuste", 224),
            ("limites", 128),
            ("examen", 144),
            ("camara", 96),
            ("desafio", 96),
            ("factores", 32),
        ]
    )
}


def atlas(h, r):
    # Misma ponderación que los 13 centros materiales de 67. Agregar cada coeficiente por banda de demora.
    idx, (a, b, c), _ = h.layers[h.target]
    v, u = np.divmod(idx, r["width"])
    uv = h.p65["uv"][v, u].astype(float)
    _, ix, w, _, _ = signals(h, dict(r, case="nulo", law61="nulo", goal=None), np.array([0.0]))
    mu = w @ uv
    xy = (uv - mu) / np.sqrt(w @ ((uv - mu) ** 2))
    angle = np.arange(8) * np.pi / 4
    spoke = np.stack((np.cos(angle), np.sin(angle)), 1)
    grid = np.concatenate((np.zeros((1, 2)), 0.78 * spoke[::2], 1.49 * spoke))
    m = np.exp(-np.sum((xy[:, None] - grid[None]) ** 2, -1) / 0.30) * w[:, None]
    m = (m / m.sum(0)).T
    base = h.rest.reshape(-1, 3)[idx] - h.fixedSpec.reshape(-1)[idx, None]
    rest = m @ base
    basis = np.zeros((3, 13, 13, 3))
    for j in range(13):
        use = ix == j
        for i, coef in enumerate((a, b, c)):
            basis[i, :, j] = m[:, use] @ coef[use]
    return rest, basis


def ideal(target, r, y, t):
    rest, coef = target
    u = (r["amp"] * np.clip((t + 1.6) / 0.35, 0.0, 1.0))[:, None] * y
    value = rest + sum(np.einsum("ijc,tj->tic", coef[j], u ** (j + 1)) for j in range(3))
    # Respuesta difusa RGB de la piel bajo luz fija. Una gamma común tras la integración espacial.
    return (255 * np.clip(value, 0.0, 1.0) ** (1 / 2.2)).astype("f")


class Shade(Mechanics):
    def compress(self, im, t):
        super().compress(im, t)
        if t <= 0 or not self.r["shadow68"]:
            return
        if not hasattr(self, "stripe"):
            self.stripe = self.rel[:, 0] / 7.0 + self.rel[:, 1] / 15.0
        a = (
            self.r["shadow68"]
            * (1 - np.exp(-t * 3.0))
            * np.exp(-0.5 * ((t - self.r["when68"]) / 1.8) ** 2)
        )
        shift = 0.55 * np.sin(t * 0.8 + self.r["phase"])
        im[self.y, self.x] *= (1 - a * self.fade * np.exp(-0.8 * (self.stripe - shift) ** 2))[:, None]


def intervention(r, bits):
    # Conservar el mismo tejido, la misma cámara física y el mismo ruido en cada par.
    o = dict(r)
    if not bits & 1:
        o.update(tilt=0.0, depth62=0.0, roll51=0.0, zoom51=0.0, move=0.0)
    if not bits & 2:
        o.update(shine62=0.0, spec=False, sweep=0.0)
    if not bits & 4:
        o.update(shadow68=0.0, contact65=0.0)
    if not bits & 8:
        o.update(auto=False, flicker=0.0, pulse=0.0, wb=0.0)
    else:
        o.update(auto=True)
    return o


def design(name, seed):
    rng = np.random.default_rng([68103, seed])
    if name in ("factores", "desafio") or name in TRAIN and seed % 3 == 0:
        cfg, h = scene(seed, "giro")
        condition = "giro"
    else:
        cfg, h, condition = config(
            "camara"
            if name == "camara" or (name in (*TRAIN, "limites") and seed % 5 == 1)
            else "ajuste",
            seed,
        )
    cfg.update(when68=float(rng.uniform(2.0, 9.6)), shadow68=0.0)
    if name == "desafio":
        cfg.update(
            shadow68=float(rng.uniform(0.14, 0.48)),
            peak62=float(rng.uniform(4.0, 9.85)),
            span62=float(rng.uniform(1.2, 2.85)),
            auto=True,
            crf=int(rng.choice([18, 24, 26])),
        )
    if name == "factores" or (name in TRAIN and seed % 3 == 0):
        cfg.update(shadow68=float(rng.uniform(0.10, 0.41)))
    variants = series("examen", seed)
    if name == "factores":
        for bits in range(16):
            for case in variants[:2]:
                yield intervention(dict(cfg, contact65=0.72), bits), h, condition, case, bits
    else:
        for case in variants:
            yield dict(cfg, contact65=case[3]), h, condition, case, -1
        if name in TRAIN:
            # Pareja lenta con un cambio de óptica independiente de la ley de relleno.
            alt = dict(
                cfg,
                shine62=float(rng.uniform(0.18, 0.44)),
                spec=True,
                sweep=0.22,
                shadow68=float(rng.uniform(0.12, 0.43)),
                tilt=float(rng.uniform(4.0, 13.0)),
                peak62=float(rng.uniform(2.0, 9.5)),
                contact65=0.75,
            )
            bits = int(rng.integers(0, 16))
            if (not bits & 15 and condition == "estable") or (not bits & 6 and cfg["shine62"] == 0):
                bits |= 4
            for case in variants[:2]:
                yield intervention(alt, bits), h, condition, case, bits


def work(job):
    name, seed = job
    dst = ROOT / name
    data = {k: [] for k in ("rgb", "z", "g", "clean")}
    rows = []
    obs = []
    curves = []
    old = None
    for j, (cfg, h, stage, (kind, law, z, _), bits) in enumerate(design(name, seed)):
        key = sha256(f"68/{seed}/{j}".encode()).hexdigest()[:24]
        goal = z if kind in ("lento", "corto") else None
        r = dict(cfg, key=key, case=kind, law61=law, virtual=z, goal=goal, limit61=0.105)
        path = dst / "clips" / (key + ".mp4")
        if j == 0:
            target = atlas(h, r)
        if bits != old:
            h.lookup62 = {}
            h.baseMaps = {}
            old = bits
        with patch("motor65.field", signals), patch("motor65.Mechanics", Shade):
            meta, cam, (t, d) = render(dst / "clips", h, r, h, refine=True)
        assert meta["sha256"] == sha(path)
        ii = samples(r["fps"], len(t))
        frames = decode(path, ii)
        tt = t[ii]
        if j == 0 or (bits >= 0 and j % 2 == 0):
            track, weights = tracking(h, r, cam, tt)
        y, _, _, check, _ = signals(h, r, t)
        np.testing.assert_allclose(d, check)
        cross = (d[ii] <= 0.10000001) & (kind != "nulo")
        g = np.stack(
            (
                np.ones_like(tt),
                tt,
                d[ii],
                cross,
                np.full_like(tt, -1 if goal is None else goal),
                np.full_like(tt, r["release"]),
            ),
            1,
        )
        data["clean"].append(ideal(target, r, y[ii], tt))
        data["z"].append(np.concatenate((track, (y[ii] @ weights.T)[..., None]), -1).astype("f"))
        data["g"].append(g.astype("f"))
        data["rgb"].append(frames)
        curves.append(d)
        row = dict(
            seed=seed,
            key=key,
            sha=meta["sha256"],
            condition=stage,
            case=kind,
            T=goal,
            law=law,
            bits=bits,
            glove=bool(h.glove),
            fingers=h.n,
            start=r["start"],
            fps=r["fps"],
            release=r["release"],
            auto=r["auto"],
            crf=r["crf"],
            frames=len(ii),
        )
        if kind in ("gemelo", "detenido"):
            at = int(np.flatnonzero(curves[j - 1] != d)[0])
            assert 0 < t[at] <= rows[j - 1]["T"] + 0.051
            assert np.array_equal(data["rgb"][j - 1][ii < at], frames[ii < at])
            row.update(shared=int((ii < at).sum()), fork=float(t[at]))
        if bits >= 0:
            np.testing.assert_allclose(data["clean"][j], data["clean"][j % 2], atol=0.00001)
        if name not in TRAIN and name != "factores":
            e, detail = decide(*visit(path), "60")
            hit, why = read(path)
            row.update(
                base={k: float(e[k]) for k in ("onset", "at", "t90")} if e else None,
                why=detail["why"],
                reason=why,
            )
            if hit:
                row.update(onset=float(hit["onset"]), at=float(hit["at"]))
                obs.append(
                    dict(index=j, **{k: hit[k] for k in ("x", "q", "support", "rest", "z", "zr", "qr")})
                )
        rows.append(row)
    np.savez(dst / f"{seed}.npz", **{k: np.stack(v) for k, v in data.items()})
    if obs:
        np.savez(dst / f"{seed}-vid.npz", **{k: np.stack([s[k] for s in obs]) for k in obs[0]})
    save(dst / f"{seed}.json", rows)
    return seed


def collect(name):
    dst = ROOT / name
    rows = []
    obs = []
    for seed in SETS[name]:
        p = dst / f"{seed}-vid.npz"
        if p.exists():
            with np.load(p, allow_pickle=False) as f:
                a = dict(f)
            a["index"] += len(rows)
            obs.append(a)
        rows.extend(json.loads((dst / f"{seed}.json").read_text()))
    assert len(rows) == len(SETS[name]) * (8 if name in TRAIN else 32 if name == "factores" else 6)
    if obs:
        np.savez(ROOT / (name + "-vid.npz"), **{k: np.concatenate([s[k] for s in obs]) for k in obs[0]})
    save(ROOT / (name + ".json"), rows)
    print(name, len(rows), len({r["sha"] for r in rows}), sum(r["frames"] for r in rows), flush=True)


if __name__ == "__main__":
    for name in sys.argv[1:]:
        dst = ROOT / name
        (dst / "clips").mkdir(parents=True, exist_ok=True)
        todo = [(name, i) for i in SETS[name] if not (dst / f"{i}.json").exists()]
        start = time.monotonic()
        with ProcessPoolExecutor(int(os.getenv("NCPU", "14")), initializer=pool_init) as pool:
            for i, _ in enumerate(pool.map(work, todo)):
                if (i + 1) % 16 == 0:
                    print(name, i + 1, round(time.monotonic() - start, 1), flush=True)
        collect(name)
