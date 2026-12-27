"""Desafío independiente, factorial y simétrico en MP4. No evalúa ningún lector."""

import argparse
import json
from concurrent.futures import ProcessPoolExecutor, as_completed
from hashlib import sha256
from pathlib import Path
from time import monotonic

import cv2 as cv
import numpy as np
import peliculas82 as base

sim = base.sim
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2] / "build" / "ciclos90" / "estres"
NAME = "reto"
FOLDER = ROOT / NAME
SEEDS = range(4100001, 4100049)
BANDS = ((1.30, 4.0), (4.0, 6.0), (6.0, 8.0), (8.0, 9.50))
ARMS = ("limpio", "luz", "movimiento", "ambos")


def read(path):
    return json.loads(path.read_text())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def atomic(path, value):
    if path.exists():
        assert read(path) == value
        return
    tmp = path.with_suffix(".part")
    tmp.write_text(json.dumps(value, indent=1, allow_nan=False) + "\n")
    tmp.replace(path)


def design(seed):
    assert seed in SEEDS
    i = seed - SEEDS.start
    camera = ("examen", "replica")[i // 24]
    augmented = i % 24 >= 12
    # Un ejemplar por cámara y contraste en cada tercio de cada banda.
    slot = int(np.random.default_rng([90413, i // 12]).permutation(12)[i % 12])
    band = slot % 4
    a, b = BANDS[band]
    u = np.random.default_rng([90111, seed])
    f = (slot // 4 + u.uniform()) / 3.0
    target = float(a + (b - a) * f)
    if i < 12 and slot == 0:
        target = 1.30
    if i >= 36 and slot == 11:
        target = 9.50
    tissue = (2.0, 3.25, 4.5)[slot // 4] if augmented else 1.0
    exposure = float(u.choice([0.88, 1.16, 1.48, 1.8, 2.1])) if augmented else 1.0
    return camera, tissue, exposure, target


def schedule(seed):
    """La función no conoce clase, tiempo, dosis tisular ni punto de bifurcación."""
    rng = np.random.default_rng([90157, seed])
    return dict(
        lightStart=float(rng.uniform(0.50, 0.93)),
        cameraStart=float(rng.uniform(0.04, 0.35)),
        lightAngle=float(rng.uniform(-np.pi, np.pi)),
        lightPhase=float(rng.uniform(-np.pi, np.pi)),
        lightPeriod=float(rng.uniform(1.65, 4.65)),
        power=float(rng.uniform(0.13, 0.33)),
        motionPhase=float(rng.uniform(-np.pi, np.pi)),
        motionPeriod=float(rng.uniform(1.8, 4.8)),
        drift=float(rng.uniform(2.4, 5.2)),
        roll=float(rng.uniform(2.5, 6.5)),
        zoom=float(rng.uniform(0.015, 0.043)),
    )


def series(group, seed):
    assert group == NAME
    camera, A, E, T = design(seed)
    a, b = list(base.gen.banco.series(camera, seed))[2:4]
    cfg, h, stage, amp = a
    stop = b[0]
    assert stop["case"] == "parada" and stop["ceiling"] > 0.1
    shared = dict(
        cfg,
        virtual=T,
        tissue81=A,
        exposure81=E,
        spec=False,
        sweep=0.0,
        shine62=0.0,
        shadow68=0.0,
        tilt=0.0,
        depth62=0.0,
        roll51=0.0,
        zoom51=0.0,
        move=0.0,
        auto=False,
        flicker=0.0,
        wb=0.0,
        pulse=0.0,
        flare=0.0,
        duration=1.0,
        schedule90=schedule(seed),
    )
    for j in range(8):
        r = dict(
            shared,
            key=sha256(f"capilar/reto90/v1/{seed}/{j}".encode()).hexdigest()[:24],
            arm90=j // 2,
        )
        if j % 2:
            r.update(
                case="parada",
                mode=stop["mode"],
                ceiling=stop["ceiling"],
                soft=stop["soft"],
                goal=None,
            )
        else:
            r.update(case="lento", mode="completa", ceiling=0.0, soft=0.0, goal=T)
        yield r, h, stage, amp


def paths(cfg, w, h):
    """Trayectorias en el reloj de la cámara. El primer índice positivo es 1/30 s."""
    t = np.arange(301, dtype=float) / 30
    z = np.maximum(t - cfg["lightStart"], 0.0)
    fade = 1.0 - np.exp(-z / 0.18)
    phase = 2 * np.pi * z / cfg["lightPeriod"] + cfg["lightPhase"]
    light = np.stack(
        [
            6.2 * np.sin(phase),
            2.3 * np.sin(1.61 * phase + 0.7),
            cfg["power"] * fade * (0.68 + 0.32 * np.cos(1.33 * phase)),
        ],
        axis=1,
    ).astype("f")
    z = np.maximum(t - cfg["cameraStart"], 0.0)
    fade = 1.0 - np.exp(-z / 0.34)
    phase = 2 * np.pi * z / cfg["motionPeriod"] + cfg["motionPhase"]
    angle = cfg["roll"] * fade * np.sin(phase)
    scale = 1 + cfg["zoom"] * fade * np.sin(0.72 * phase + 0.64)
    mat = np.stack(
        [
            cv.getRotationMatrix2D(((w - 1) * 0.5, (h - 1) * 0.5), float(a), float(s))
            for a, s in zip(angle, scale)
        ]
    )
    mat[:, :, 2] += (
        cfg["drift"]
        * (w / 90)
        * fade[:, None]
        * np.stack((np.sin(0.89 * phase), 0.7 * np.cos(1.21 * phase)), axis=1)
    )
    return light, mat.astype("f")


def paint(h, r, dest, camera, fields):
    # Mantener el generador físico hasta la composición. Añadir el foco antes del
    # operador y trasladar la imagen entera después, antes de ganancia y ruido.
    height, w = h.rest.shape[:2]
    p = r["schedule90"]
    light, mat = paths(p, w, height)
    if r["arm90"] & 1:
        ix = h.layers[h.target][0]
        y, x = np.divmod(ix, w)
        pos = sim.material(h, r)[0][0]
        u, v = ((a - b).astype("f") * (90 / w) for a, b in zip((x, y), pos))
        cs, sn = (
            np.float32(np.cos(p["lightAngle"])),
            np.float32(np.sin(p["lightAngle"])),
        )
        a, b = u * cs + v * sn, v * cs - u * sn
        tint = np.array([1.0, 0.94, 0.87], "f")
        original = camera.compress

        def compress(rgb, sec):
            original(rgb, sec)
            if sec <= p["lightStart"]:
                return
            dx, dy, value = light[round(sec * 30)]
            spot = value * np.exp(-((a - dx) ** 2 / 6 + (b - dy) ** 2 / 21))
            rgb.reshape(-1, 3)[ix] += spot[:, None] * tint

        camera.compress = compress
    if r["arm90"] & 2:
        warp = camera.warpAffine

        def rotated(rgb, affine, size, **kw):
            image = warp(rgb, affine, size, **kw)
            if camera.n / 30 <= p["cameraStart"]:
                return image
            return cv.warpAffine(image, mat[camera.n], size, **kw)

        camera.warpAffine = rotated
    return base.gen.render(h, r, dest, camera, fields)


def publish(file, rows):
    seed = int(file.stem)
    cam, A, E, T = design(seed)
    plan = schedule(seed)
    assert len(rows) == 8
    # El escritor original solo calcula fork de los primeros pares.
    fork = rows[1]["fork"]
    assert fork and rows[3]["fork"] == fork
    for j, r in enumerate(rows):
        assert r["T"] == (None if j % 2 else T)
        r.update(
            index82=j,
            camera81=cam,
            tissue81=A,
            exposure81=E,
            paired82=rows[j ^ 1]["key"],
            arm90=ARMS[j // 2],
            light90=bool(j & 2),
            motion90=bool(j & 4),
            schedule90=plan,
            clean82=rows[j % 2]["key"],
            fork=fork if j % 2 else None,
            artifactStart82=plan["lightStart"] if j & 2 else None,
            artifactDuration82=10.0 - plan["lightStart"] if j & 2 else None,
            artifactStrength82=plan["power"] if j & 2 else None,
        )
    atomic(file, rows)


def init():
    import capturar82

    sim.pool_init()
    sim.ROOT = capturar82.HOME = ROOT
    sim.save = publish
    sim.series = series
    sim.paint = paint


def generate(seed):
    import capturar82

    file = FOLDER / f"{seed}.json"
    if not file.exists():
        assert sim.work((NAME, seed)) == seed
    rows = read(file)
    assert len(rows) == 8
    for j, r in enumerate(rows):
        assert (r["seed"], r["index82"]) == (seed, j)
        path = FOLDER / "clips" / (r["key"] + ".mp4")
        capturar82.process((path, r["sha"]))
    return seed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, choices=[1, 2, 3, 4], default=4)
    parser.add_argument("--audit", action="store_true")
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError("Ejecutar sin -O")
    (ROOT / "raw").mkdir(parents=True, exist_ok=True)
    (FOLDER / "clips").mkdir(parents=True, exist_ok=True)
    start = monotonic()
    if not args.audit:
        with ProcessPoolExecutor(args.workers, initializer=init) as pool:
            tasks = [pool.submit(generate, s) for s in SEEDS]
            for i, job in enumerate(as_completed(tasks), 1):
                print("raw", i, job.result(), round(monotonic() - start, 1), flush=True)
    from auditar90 import seal

    seal(args.workers)


if __name__ == "__main__":
    main()
