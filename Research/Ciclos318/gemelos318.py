"""Crear cuartetos sintéticos con cámara idéntica y dos velocidades de recuperación."""

import argparse
import json
from concurrent.futures import ProcessPoolExecutor, as_completed
from hashlib import sha256
from pathlib import Path
from time import monotonic, sleep

import numpy as np

HERE = Path(__file__).resolve().parent
BUILD = HERE.parents[1] / "build/ciclos318/gemelos"
SEEDS = range(27000001, 27000097)
SPLIT = SEEDS.start + 72


def init():
    import cv2 as cv
    import torch
    from banco317 import g, schedule

    g.SEEDS = SEEDS
    g.ROOT = BUILD
    g.FOLDER = BUILD / "clips"
    g.setup()
    g.base.schedule = schedule
    g.base.sim.pool_init()
    cv.setNumThreads(1)
    torch.set_num_threads(1)


def settings(seed):
    rng = np.random.default_rng([318177, seed])
    dt = float(rng.uniform(0.65, 1.85))
    a = float(rng.uniform(5.5, 8.6 - dt))
    return a, a + dt, float(rng.uniform(0.1005, 0.120))


def key_for(seed, index):
    return sha256(f"gemelos318/{seed}/{index}".encode()).hexdigest()[:24]


def generate(seed):
    from atlas181 import detail
    from banco317 import g
    from datos186 import transform
    from local142 import registered

    dest = BUILD / f"{seed}.npz"
    if dest.exists():
        return seed
    arm = (seed - SEEDS.start) % 4
    a, b, limit = settings(seed)
    base = g.base
    cfg, h, _, _ = next(base.series(base.NAME, seed))
    h.baseMaps = {}
    # Un solo diccionario base fija semilla de ruido, exposición, fase, CRF y trayectoria.
    cfg.update(arm90=arm, exposure81=1.0)
    values = []
    checks = []
    for j, t in enumerate([a, b, b, a]):
        key = key_for(seed, j)
        r = dict(cfg, virtual=t, key=key, goal=t)
        if j >= 2:
            r.update(goal=None, case="parada", mode="brusca", ceiling=limit, soft=0.0)
        cam = base.sim.Shade(r, h)
        cam.refine = True
        meta = base.paint(h, r, BUILD / "clips", cam, base.sim.fields)
        assert cam.n == 300
        ts = np.arange(-round(r["start"] * 30), 301) / 30
        d = base.sim.fields(h, r, ts)[3]
        if j >= 2:
            assert abs(d.min() - limit) < 1e-7
        checks.append(meta["sha256"])
        raw, _ = registered(BUILD / "clips" / (key + ".mp4"))
        if raw is not None:
            values.append(raw)
    x = (
        transform(detail(np.stack(values))).astype("f")
        if len(values) == 4
        else np.empty(0, "f")
    )
    assert not x.size or (x.shape == (4, 38, 92) and np.isfinite(x).all())
    tmp = dest.with_suffix(".tmp.npz")
    np.savez(
        tmp,
        x=x,
        t=np.array([a, b], dtype="f"),
        seed=seed,
        arm=arm,
        crf=int(cfg["crf"]),
        ceiling=limit,
        sha=checks,
    )
    tmp.replace(dest)
    return seed


def collect():
    fields = {k: [] for k in ("x", "t", "seed", "arm", "crf")}
    missing = []
    identical = []
    for seed in SEEDS:
        with np.load(BUILD / f"{seed}.npz", allow_pickle=False) as z:
            if len(set(z["sha"])) < 4:
                identical.append(seed)
            if not z["x"].size:
                missing.append(seed)
                continue
            for k, v in fields.items():
                v.append(z[k])
    out = {k: np.stack(v) for k, v in fields.items()}
    dst = BUILD / "reloj.npz"
    tmp = dst.with_suffix(".tmp.npz")
    np.savez_compressed(tmp, **out)
    tmp.replace(dst)
    print(dst, out["x"].shape, missing, identical, flush=True)
    return out


def audit_mp4(seed):
    """Verificar los cuatro clips de una mano sin usar los perfiles para elegir los casos."""
    import cv2 as cv

    deadline = monotonic() + 900
    path = BUILD / f"{seed}.npz"
    while not path.exists() and monotonic() < deadline:
        sleep(1)
    cv.setNumThreads(1)
    with np.load(path, allow_pickle=False) as z:
        assert int(z["seed"]) == seed and int(z["arm"]) == (seed - SEEDS.start) % 4
        assert np.array_equal(z["t"], np.asarray(settings(seed)[:2], dtype="f"))
        assert float(z["ceiling"]) == settings(seed)[2]
        digests = z["sha"].tolist()
        complete = bool(z["x"].size)
    paths = [BUILD / "clips" / (key_for(seed, j) + ".mp4") for j in range(4)]
    assert [sha256(p.read_bytes()).hexdigest() for p in paths] == digests
    cs = [
        cv.VideoCapture(str(p), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
        for p in paths
    ]
    try:
        frames = int(cs[0].get(cv.CAP_PROP_FRAME_COUNT))
        assert frames > 301
        assert all(
            c.get(cv.CAP_PROP_FPS) == 30
            and int(c.get(cv.CAP_PROP_FRAME_COUNT)) == frames
            for c in cs
        )
        first = [None] * 3
        for i in range(frames):
            x = [c.read()[1] for c in cs]
            assert all(im is not None for im in x)
            for j, (a, b) in enumerate([(0, 1), (0, 3), (1, 2)]):
                if first[j] is None and cv.norm(x[a], x[b], cv.NORM_INF) > 0:
                    first[j] = (i - frames + 301) / 30.0
            if None not in first:
                break
    finally:
        for c in cs:
            c.release()
    assert all(t is None or t > 0 for t in first)
    return {"seed": seed, "complete": complete, "first": first, "sha": digests}


def summary():
    # El control de píxeles se puede adelantar mientras finaliza el renderizado.
    details = [audit_mp4(seed) for seed in SEEDS]
    manifest = BUILD / "manifiesto.json"
    manifest.write_text(json.dumps(details, indent=2) + "\n")
    dest = BUILD / "reloj.npz"
    deadline = monotonic() + 90
    while not dest.is_file() and monotonic() < deadline:
        sleep(1)
    with np.load(dest, allow_pickle=False) as f:
        out = {k: f[k] for k in f.files}
    seeds = out["seed"]
    assert np.array_equal(seeds, [r["seed"] for r in details if r["complete"]])
    assert all(
        v.dtype == np.dtype("f" if k in ("x", "t") else "int64") for k, v in out.items()
    )
    assert out["x"].shape == (len(seeds), 4, 38, 92) and out["t"].shape == (
        len(seeds),
        2,
    )
    assert (
        np.isfinite(out["x"]).all()
        and (np.diff(out["t"]) >= 0.65).all()
        and (np.diff(out["t"]) <= 1.85).all()
    )
    assert out["t"].min() >= 5.5 and out["t"].max() <= 8.6
    for i, seed in enumerate(seeds):
        with np.load(BUILD / f"{seed}.npz", allow_pickle=False) as f:
            assert all(np.array_equal(a[i], f[k]) for k, a in out.items())

    def group(mask):
        return {
            "n": int(mask.sum()),
            "arms": np.bincount(out["arm"][mask], minlength=4).tolist(),
        }

    result = {
        "description": "96 manos simuladas. Cada mano conserva cámara, trayectoria, luz, ruido, ley de recuperación, CRF y exposición en cuatro películas. Solo varían la velocidad y la presencia de una detención.",
        "order": ["T corto", "T largo", "detención del largo", "detención del corto"],
        "arms": ["limpio", "luz", "movimiento", "ambos"],
        "split": "Semillas 27000001 a 27000072 para entrenamiento, 27000073 a 27000096 para selección. Una mano sin los cuatro perfiles queda fuera por completo.",
        "training": group(seeds < SPLIT),
        "validation": group(seeds >= SPLIT),
        "missing": [r["seed"] for r in details if not r["complete"]],
        "movies": len(details) * 4,
        "identicalBytes": [r["seed"] for r in details if len(set(r["sha"])) < 4],
        "identicalFrames": [r["seed"] for r in details if None in r["first"]],
        "firstVisibleAfterT90": sum(
            r["first"][j + 1] is not None and r["first"][j + 1] > settings(r["seed"])[j]
            for r in details
            for j in (0, 1)
        ),
        "visualAudit": "En los 192 pares de recuperación y detención se mide la primera diferencia de cualquier píxel decodificado respecto al T90 continuo. Las parejas idénticas se contabilizan aparte. En el par de velocidades y los dos pares de desenlace se exige igualdad hasta la retirada incluida.",
        "crf": np.unique(out["crf"]).tolist(),
        "stopRange": [0.88, 0.8995],
        "shapes": {k: list(v.shape) for k, v in out.items()},
        "path": "build/ciclos318/gemelos/reloj.npz",
        "sha256": sha256(dest.read_bytes()).hexdigest(),
        "manifestSHA256": sha256(manifest.read_bytes()).hexdigest(),
        "sourceSHA256": sha256(Path(__file__).read_bytes()).hexdigest(),
    }
    (HERE / "Gemelos318.json").write_text(
        json.dumps(result, indent=2, allow_nan=False, ensure_ascii=False) + "\n"
    )
    print(result, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--verificar",
        action="store_true",
        help="Solo verificar y resumir los MP4 y perfiles generados.",
    )
    if parser.parse_args().verificar:
        summary()
        return
    (BUILD / "clips").mkdir(exist_ok=True, parents=True)
    t0 = monotonic()
    with ProcessPoolExecutor(4, initializer=init) as pool:
        jobs = [pool.submit(generate, seed) for seed in SEEDS]
        for i, f in enumerate(as_completed(jobs), 1):
            seed = f.result()
            if i <= 4 or i % 4 == 0:
                print(i, seed, round(monotonic() - t0, 2), flush=True)
    collect()
    summary()


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Activar aserciones")
    main()
