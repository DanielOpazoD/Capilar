"""Pares de videos con igual historia óptica hasta la detención. Geometría reservada al supervisor."""

import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch

import cv2 as cv
import numpy as np
from banco51 import transport
from banco61 import field
from banco63 import decide, pool_init, read, visit
from capas66 import decode, samples, save, scene, sha
from motor65 import render

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1] / "build/r67"
OUT = HERE.parents[2] / "outputs/Capilar-67"
SETS = {
    "piloto": (2400001, 6),
    "entrena": (2401001, 512),
    "verifica": (2402001, 64),
    "ajuste": (2403001, 208),
    "examen": (2404001, 144),
    "camara": (2405001, 80),
}
TRAIN = ("entrena", "verifica")


def seeds(name):
    i, n = SETS[name]
    return range(i, i + n)


def series(name, seed):
    rng = np.random.default_rng([67761, seed])
    law = ["simple", "doble", "pausa"][int(rng.integers(3))]
    pen = float(rng.choice([0, 0.65, 0.92]))
    slow = float(rng.uniform(6, 9.5))
    fast = float(rng.uniform(1.2, 5.88))
    a = [
        ("lento", law, slow, pen),
        ("gemelo", law, slow, pen),
        ("corto", law, fast, pen),
        ("detenido", law, fast, pen),
        ("nulo", "nulo", fast, pen),
        ("activo", law, float(rng.uniform(10.12, 12.8)), pen),
    ]
    if name in TRAIN:
        return a[:3] + [a[3 + seed % 3]]
    return a


def signals(h, r, t):
    # Congelar la misma trayectoria, incluida la heterogeneidad local, en el 89,5 % global.
    y, ix, w, d, _ = field(
        h, {**r, "goal": None if r["case"] in ("nulo", "activo") else r["virtual"]}, t
    )
    if r["case"] in ("gemelo", "detenido"):
        j = int(np.flatnonzero(d < 0.105)[0])
        alpha = (d[j - 1] - 0.105) / (d[j - 1] - d[j])
        y[j:] = y[j - 1] + alpha * (y[j] - y[j - 1])
        d = y @ np.bincount(ix, weights=w, minlength=13)
        assert abs(float(d.min()) - 0.105) < 1.0e-7
    return y, ix, w, d, r["goal"]


def material(h, r):
    # Definir los centros en el atlas del dedo. Cada centro representa una pequeña región ponderada.
    ids = h.layers[h.target][0]
    v, u = np.divmod(ids, r["width"])
    uv = h.p65["uv"][v, u].astype(float)
    _, ix, w, _, _ = signals(h, dict(r, case="nulo", law61="nulo", goal=None), np.array([0.0]))
    mu = w @ uv
    sigma = np.sqrt(w @ ((uv - mu) ** 2))
    xy = (uv - mu) / sigma
    angles = np.arange(8) * np.pi / 4
    anchors = np.stack([np.cos(angles), np.sin(angles)], 1)
    grid = np.concatenate((np.zeros((1, 2)), 0.78 * anchors[::2], 1.49 * anchors))
    m = np.exp(-np.sum((xy[:, None] - grid[None]) ** 2, -1) / 0.30) * w[:, None]
    m = (m / m.sum(0)).T
    pos = m @ np.stack([u, v], 1)
    weights = np.stack([np.bincount(ix, weights=z, minlength=13) for z in m])
    assert np.isfinite(pos).all()
    return pos.astype("f"), weights


def tracking(h, r, cam, times):
    # Invertir el mismo mapa del material que se usó al generar las imágenes.
    pos, weights = material(h, r)
    result = []
    scale = np.array([48 / h.depth.shape[1], 80 / h.depth.shape[0]])
    xy = (cam.y, cam.x)
    flow = np.zeros((*h.depth.shape, 2), "f")

    def remap(a, p):
        return cv.remap(a, p[:, None, :], None, cv.INTER_LINEAR)[:, 0]

    for sec in times:
        k = round(sec * r["fps"])
        current = pos.copy()
        err = 0.0
        if sec > -1.6:
            if k > 0:
                flow[xy] = cam.lookup[k - 1][0][:, 0] - cam.orig
            else:
                flow[xy] = cam.cache[max(k, round(-1.25 * r["fps"]))][0]
            for _ in range(8):
                current = pos - remap(flow, current)
            err = np.linalg.norm(current + remap(flow, current) - pos, axis=-1)
        q = np.clip(max((-1.67 - sec) / 0.39, sec / r["release"]), 0.0, 1.0)
        vis = np.ones(13)
        if q < 1:
            op, _, _ = h.operator(q)
            mask = np.ones(h.depth.shape, "f")
            mask.flat[op] = 0.0
            vis = remap(cv.GaussianBlur(mask, (0, 0), 1.4), current)
        if k > 0:
            a = transport(r, sec)
            current = current @ a[:, :2].T + a[:, 2]
        z = (current + 0.5) * scale - 0.5
        vis = (
            vis
            * (z[:, 0] >= 0)
            * (z[:, 1] >= 0)
            * (z[:, 0] < 48)
            * (z[:, 1] < 80)
            * (np.asarray(err) < 0.6)
        )
        result.append(np.column_stack((z, vis)))
    return np.stack(result), weights


def config(name, seed):
    part = seed % 4
    stage = "giro" if part == 0 or (part == 1 and name not in TRAIN) else "usual"
    cfg, h = scene(seed, stage)
    if part == 3 or (part == 2 and name in TRAIN):
        cfg.update(
            move=0.35 * cfg["move"],
            tilt=0.25 * cfg["tilt"],
            roll51=0.0,
            zoom51=0.0,
            depth62=0.25 * cfg["depth62"],
            shine62=0.0,
        )
        stage = "estable"
    if name == "camara":
        cfg.update(auto=True, lag=0.10 if seed % 2 else 1.85, crf=17 if (seed // 4) % 2 else 25)
    assert cfg["wave"]
    return cfg, h, stage


def work(args):
    name, seed = args
    dst = ROOT / name
    cfg, h, stage = config(name, seed)
    xx = []
    gg = []
    zz = []
    obs = []
    rows = []
    curves = []
    for j, (kind, law, z, pen) in enumerate(series(name, seed)):
        key = sha256(f"67/{seed}/{j}".encode()).hexdigest()[:24]
        goal = z if kind in ("lento", "corto") else None
        r = dict(cfg, key=key, case=kind, law61=law, virtual=z, goal=goal, limit61=0.105, contact65=pen)
        path = dst / "clips" / (key + ".mp4")
        with patch("motor65.field", signals):
            meta, cam, (t, d) = render(dst / "clips", h, r, h, refine=True)
        assert meta["sha256"] == sha(path)
        ii = samples(r["fps"], len(t))
        frames = decode(path, ii)
        tt = t[ii]
        if j == 0:
            track, weights = tracking(h, r, cam, tt)
        y, ix, w, check, _ = signals(h, r, t)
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
        zz.append(np.concatenate((track, (y[ii] @ weights.T)[..., None]), -1).astype("f"))
        gg.append(g.astype("f"))
        xx.append(frames)
        curves.append(d)
        row = dict(
            seed=seed,
            key=key,
            sha=meta["sha256"],
            condition=stage,
            case=kind,
            T=goal,
            law=law,
            shadow=pen,
            glove=h.glove,
            fingers=h.n,
            start=r["start"],
            fps=r["fps"],
            release=r["release"],
            auto=r["auto"],
            crf=r["crf"],
            frames=len(ii),
        )
        if kind == "gemelo":
            at = int(np.flatnonzero(curves[0] != d)[0])
            assert t[at] > 0 and t[at] <= rows[0]["T"] + 0.051
            assert np.array_equal(xx[0][ii < at], frames[ii < at])
            row.update(shared=int((ii < at).sum()), fork=float(t[at]))
        if name not in TRAIN:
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
    np.savez(dst / f"{seed}.npz", rgb=np.stack(xx), z=np.stack(zz), g=np.stack(gg))
    if obs:
        np.savez(dst / f"{seed}-vid.npz", **{k: np.stack([s[k] for s in obs]) for k in obs[0]})
    save(dst / f"{seed}.json", rows)
    return seed


def collect(name):
    dst = ROOT / name
    rows = []
    obs = []
    for seed in seeds(name):
        path = dst / f"{seed}-vid.npz"
        if path.exists():
            with np.load(path, allow_pickle=False) as f:
                a = dict(f)
            a["index"] += len(rows)
            obs.append(a)
        rows.extend(json.loads((dst / f"{seed}.json").read_text()))
    assert len(rows) == len(seeds(name)) * (4 if name in TRAIN else 6)
    assert len({r["sha"] for r in rows}) == len(rows)
    if obs:
        np.savez(ROOT / (name + "-vid.npz"), **{k: np.concatenate([s[k] for s in obs]) for k in obs[0]})
    save(ROOT / (name + ".json"), rows)
    print(name, len(rows), sum(r["frames"] for r in rows), flush=True)


def pack():
    data = {}
    for name in TRAIN:
        n = 4 * len(seeds(name))
        for k, shape in [("rgb", (80, 48, 3)), ("z", (13, 4)), ("g", (6,))]:
            a = np.zeros((n, 64, *shape), "u1" if k == "rgb" else "f")
            for i, seed in enumerate(seeds(name)):
                with np.load(ROOT / name / f"{seed}.npz", allow_pickle=False) as v:
                    b = v[k]
                a[i * 4 : i * 4 + 4, : b.shape[1]] = b
            data[name + "_" + k] = a
    path = ROOT / "banco67.npz"
    np.savez_compressed(path, **data)
    print("paquete", path.stat().st_size, sha(path))


if __name__ == "__main__":
    for name in sys.argv[1:]:
        if name == "paquete":
            pack()
            continue
        dst = ROOT / name
        (dst / "clips").mkdir(parents=True, exist_ok=True)
        ids = [i for i in seeds(name) if not (dst / f"{i}.json").exists()]
        start = time.monotonic()
        with ProcessPoolExecutor(int(os.getenv("NCPU", "13")), initializer=pool_init) as p:
            for i, v in enumerate(p.map(work, [(name, i) for i in ids])):
                if (i + 1) % 16 == 0:
                    print(name, i + 1, round(time.monotonic() - start, 1), flush=True)
        collect(name)
