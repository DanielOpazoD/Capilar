"""Manos disjuntas y controles emparejados con la misma cámara, mecánica y duración."""

import hashlib
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from banco63 import decide, pool_init, read, visit
from motor65 import render

from capas66 import ROOT, H, N, W, decode, samples, save, scene, sha, target

SETS = dict(
    piloto=(2300001, 4),
    entrena=(2301001, 256),
    verifica=(2302001, 32),
    ajuste=(2303001, 96),
    examen=(2304001, 160),
    estable=(2305001, 128),
    camara=(2306001, 96),
)
TRAIN = ("entrena", "verifica")


def series(name, seed):
    rng = np.random.default_rng([66004, seed])
    phase = ("simple", "doble", "pausa")[int(rng.integers(3))]

    def num(a, b):
        return float(rng.uniform(a, b))

    def choose(v):
        return v[int(rng.integers(len(v)))]

    pen = choose((0.0, 0.65, 0.92))
    if name in TRAIN:
        yield "cruce", phase, num(1.0, 9.7), pen, 0.105
        law = choose(("nulo", "nulo", "detenido", "detenido", "parcial"))
        yield "control", law, num(1.1, 8.4), pen, choose((0.105, 0.115, 0.15, 0.25))
    else:
        x = num(1.2, 3.0)
        yield "rapido", phase, x, pen, 0.105
        yield "medio", phase, num(3.1, 5.9), pen, 0.105
        yield "lento", phase, num(6.0, 9.5), pen, 0.105
        yield "nulo", "nulo", x, pen, 0.105
        yield "detenido", "detenido", x, 0.0, 0.105
        yield "contacto", "detenido", x, choose((0.65, 0.92)), 0.105


def work(arg):
    name, seed = arg
    folder = ROOT / name
    stage = "giro" if (seed % 4 in (0, 3)) else "usual"
    if name in ("estable", "camara"):
        stage = "usual"
    cfg, h = scene(seed, stage)
    if name in ("estable", "camara"):
        cfg.update(
            move=0.35 * cfg["move"],
            tilt=0.25 * cfg["tilt"],
            roll51=0.0,
            zoom51=0.0,
            depth62=0.25 * cfg["depth62"],
            shine62=0.0,
        )
        if name == "camara":
            cfg.update(lag=1.9 if seed % 2 else 0.11, auto=True, crf=17 if seed % 4 < 2 else 25)
    rows = []
    rgb = []
    maps = []
    global_y = []
    obs = []
    for j, (kind, law, z, shadow, limit) in enumerate(series(name, seed)):
        ident = hashlib.sha256(f"66/{seed}/{j}".encode()).hexdigest()[:24]
        goal = None if law in ("nulo", "detenido", "parcial") else z
        r = dict(cfg, key=ident, law61=law, goal=goal, virtual=z, limit61=limit, contact65=shadow)
        meta, cam, truth = render(folder / "clips", h, r, h, refine=True)
        path = folder / "clips" / (ident + ".mp4")
        assert sha(path) == meta["sha256"]
        t, d = truth
        ii = samples(cfg["fps"], len(t))
        assert ii[-1] >= len(t) - 1 - cfg["fps"] / 4
        frames = decode(path, ii)
        labels = target(h, r, cam, truth, ii)
        assert frames.shape == (len(ii), H, W, 3)
        valid = np.ones(len(ii))
        v = np.column_stack((valid, t[ii], d[ii], np.full(len(ii), float(law != "nulo"))))
        if law == "nulo":
            assert not labels[..., 5:].any()
        assert not labels[t[ii] < 0, ..., 4:].any()
        if j:
            assert np.array_equal(rgb[0][0], frames[0])
            assert np.array_equal(maps[0][..., 0:2], labels[..., 0:2])
        rgb.append(frames)
        maps.append(labels)
        global_y.append(v.astype("f"))
        row = dict(
            key=ident,
            seed=seed,
            sha=meta["sha256"],
            T=goal,
            law=law,
            case=kind,
            shadow=shadow,
            condition=stage,
            glove=h.glove,
            fingers=h.n,
            start=r["start"],
            release=r["release"],
            crf=r["crf"],
            fps=r["fps"],
            width=r["width"],
            auto=r["auto"],
            frames=len(ii),
            curve=hashlib.sha256(d.tobytes()).hexdigest(),
            inverse=cam.maxResidual,
        )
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
                    dict(
                        index=j, **{k: hit[k] for k in ("x", "q", "support", "rest", "z", "zr", "qr")}
                    )
                )
        rows.append(row)
    if name not in TRAIN:
        assert rows[-1]["curve"] == rows[-2]["curve"]
        assert np.array_equal(maps[-2][..., [0, 1, 4, 5, 6]], maps[-1][..., [0, 1, 4, 5, 6]])
        assert np.array_equal(maps[2][..., :5], maps[3][..., :5])
    np.savez(folder / f"{seed}.npz", rgb=np.stack(rgb), y=np.stack(maps), g=np.stack(global_y))
    if obs:
        np.savez(folder / f"{seed}-vid.npz", **{k: np.stack([s[k] for s in obs]) for k in obs[0]})
    save(folder / f"{seed}.json", rows)
    return seed


def seeds(name):
    start, n = SETS[name]
    return range(start, start + n)


def collect(name):
    folder = ROOT / name
    rows = []
    data = []
    for seed in seeds(name):
        path = folder / f"{seed}-vid.npz"
        if path.exists():
            with np.load(path, allow_pickle=False) as a:
                q = dict(a)
            q["index"] += len(rows)
            data.append(q)
        rows.extend(json.loads((folder / f"{seed}.json").read_text()))
    n = 2 if name in TRAIN else 6
    assert len(rows) == len(seeds(name)) * n == len({r["sha"] for r in rows})
    if data:
        np.savez(
            ROOT / (name + "-vid.npz"), **{k: np.concatenate([s[k] for s in data]) for k in data[0]}
        )
    save(ROOT / (name + ".json"), rows)
    print(
        name, len(rows), "videos", sum(r["frames"] for r in rows), "fotogramas muestreados", flush=True
    )


def batches(name, ids):
    for seed in ids:
        with np.load(ROOT / name / f"{seed}.npz", allow_pickle=False) as file:
            yield tuple(
                np.pad(a, ((0, 0), (0, N - a.shape[1])) + ((0, 0),) * (a.ndim - 2))
                for a in [file[t] for t in ("rgb", "y", "g")]
            )


def pack():
    # Lista positiva. Solo los dos bancos sintéticos de desarrollo. Sin etiquetas del lector.
    arrays = {}
    for name in TRAIN:
        data = list(batches(name, seeds(name)))
        for k, v in zip(("x", "y", "g"), zip(*data)):
            arrays[name + "_" + k] = np.concatenate(v)
    path = ROOT / "banco66.npz"
    np.savez_compressed(path, **arrays)
    print(path.name, path.stat().st_size, sha(path))


if __name__ == "__main__":
    names = sys.argv[1:]
    for name in names:
        if name == "paquete":
            pack()
            continue
        start = time.monotonic()
        (ROOT / name / "clips").mkdir(exist_ok=True, parents=True)
        ids = [i for i in seeds(name) if not (ROOT / name / f"{i}.json").exists()]
        with ProcessPoolExecutor(int(os.getenv("NCPU", "13")), initializer=pool_init) as p:
            for j, i in enumerate(p.map(work, [(name, i) for i in ids])):
                if (j + 1) % 12 == 0:
                    print(name, j + 1, round(time.monotonic() - start, 2), flush=True)
        collect(name)
