"""Banco de MP4 por contrafactuales sobre la misma mano, escena y reloj."""

import json
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from time import monotonic

import cv2 as cv
import numpy as np
from banco_video80 import alternate
from simulador import banco81 as gen

sim = gen.banco.sim
ROOT = gen.ROOT.parent / "r82"
SETS = {
    "ajuste": range(3680001, 3680091),
    "prueba": range(3690001, 3690061),
    "testigo": range(3691001, 3691061),
}
SAVE = sim.save
PARENT = {1: 0, 3: 2, 6: 0, 7: 2, 8: 3, 9: 3}


def design(group, seed):
    n = len(SETS[group]) // 2
    i = seed - SETS[group].start
    camera = "examen" if i < n else "replica"
    index = i % n
    deck = np.random.default_rng([SETS[group].start, 82, i // n])
    band = int(deck.permutation(n)[index]) % 3
    slot = int(deck.permutation(n)[index])
    augmented = group == "prueba" or (
        group == "ajuste" and slot < (22 if i < n else 23)
    )
    A = (2.0, 3.25, 4.5)[slot % 3] if augmented else 1.0
    E = (0.88, 1.16, 1.48, 1.8, 2.1)[(slot // 3) % 5] if augmented else 1.0
    rng = np.random.default_rng([seed, 8263])
    lo, hi = ((4.0, 6.0), (6.0, 8.0), (8.0, 9.5))[band]
    times = [float(rng.uniform(1.25, 4)), float(rng.uniform(lo, hi))]
    onset = min(9.10, times[1] + float(rng.uniform(-0.20, 0.10)))
    width = min(10.0 - onset, float(rng.uniform(0.55, 1.75)))
    strength = float(rng.uniform(0.11, 0.31))
    return camera, A, E, times, onset, width, strength


def series(group, seed):
    camera, A, E, times, onset, width, strength = design(group, seed)
    extras = []
    for j, (cfg, h, stage, amp) in enumerate(gen.banco.series(camera, seed)):
        r = dict(cfg, tissue81=A, exposure81=E)
        if j < 4:
            r.update(virtual=times[j // 2], goal=None if j % 2 else times[j // 2])
        if j in (0, 2):
            r.update(mode="completa", ceiling=0.0, flare=0.0, duration=1.0)
            extras.append((alternate(r, seed, j), h, stage, amp))
        if j == 3:
            for mode in ("brillo", "optico"):
                k = sha256(f"82/{mode}/{seed}".encode()).hexdigest()[:24]
                extras.append(
                    (
                        dict(r, mode=mode, key=k, artifact82=(onset, width, strength)),
                        h,
                        stage,
                        amp,
                    )
                )
        yield r, h, stage, amp
    yield from extras


def render(h, r, dest, camera, fields):
    if "artifact82" in r:
        onset, duration, level = r["artifact82"]
        ix = h.layers[h.target][0]
        w = h.d.shape[1]
        y, x = np.divmod(ix, w)
        pos = sim.material(h, r)[0][0]
        u = ((x - pos[0]) * 90 / w).astype("f")
        v = ((y - pos[1]) * 90 / w).astype("f")
        original = camera.compress

        def compress(rgb, t):
            original(rgb, t)
            phase = (t - onset) / duration
            if not 0.0 < phase < 1.0:
                return
            intensity = np.float32(level * np.sin(np.pi * phase) ** 2)
            pixels = rgb.reshape(-1, 3)
            if r["mode"] == "brillo":
                spot = np.exp(-((u - 2.8 * phase + 1.4) ** 2 + (v + 1.0) ** 2) / 7.0)
                pixels[ix] += (
                    intensity * spot[:, None] * np.array([1.0, 0.94, 0.88], dtype="f")
                )
            else:
                spot = np.exp(-(u * u + v * v) / 29.0)
                pixels[ix] *= 1.0 + intensity * spot[:, None] * np.array(
                    [0.18, -1.0, -0.54], dtype="f"
                )

        camera.compress = compress
    return gen.render(h, r, dest, camera, fields)


def check_prefix(a, b, n):
    streams = [
        cv.VideoCapture(str(f), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
        for f in (a, b)
    ]
    try:
        length = int(streams[0].get(cv.CAP_PROP_FRAME_COUNT))
        assert length == streams[1].get(cv.CAP_PROP_FRAME_COUNT) and n < length
        for j in range(length):
            ok, x = streams[0].read()
            ok2, y = streams[1].read()
            assert ok and ok2
            if not np.array_equal(x, y):
                assert j >= n, (a, b, n, j)
                return j
        return length
    finally:
        for cap in streams:
            cap.release()


def publish(file, rows):
    if file.stem.isdecimal():
        seed = int(file.stem)
        group = file.parent.name
        cam, A, E, times, onset, width, level = design(group, seed)
        assert [r["T"] for r in rows] == [
            times[0],
            None,
            times[1],
            None,
            None,
            None,
            *times,
            None,
            None,
        ]
        paths = []
        for j, r in enumerate(rows):
            path = file.parent / "clips" / (r["key"] + ".mp4")
            assert sha256(path.read_bytes()).hexdigest() == r["sha"]
            paths.append(path)
            r.update(
                index82=j,
                camera81=cam,
                tissue81=A,
                exposure81=E,
                paired82=rows[PARENT[j]]["key"] if j in PARENT else None,
                artifactStart82=onset if j >= 8 else None,
                artifactDuration82=width if j >= 8 else None,
                artifactStrength82=level if j >= 8 else None,
            )
            if j in PARENT:
                ref = rows[PARENT[j]]
                for k in (
                    "seed",
                    "start",
                    "law",
                    "glove",
                    "xy",
                    "crf",
                    "auto",
                    "pulse",
                    "release",
                    "pressure",
                    "rate",
                    "atten",
                    "amplitude",
                    "condition",
                    "fingers",
                ):
                    assert r[k] == ref[k], (seed, j, k)
                if j >= 8:
                    for k in ("ceiling", "soft", "flare", "duration", "case", "T"):
                        assert r[k] == ref[k]
                stop = (
                    r["fork"]
                    if j in (1, 3)
                    else round(30 * r["start"])
                    + int(30 * (onset if j >= 8 else r["T"]))
                    + 1
                )
                r["protectedFrames82"] = stop
                r["firstDifference82"] = check_prefix(paths[PARENT[j]], path, stop)
    part = file.with_suffix(".part")
    SAVE(part, rows)
    part.replace(file)


def init():
    sim.pool_init()
    sim.ROOT = ROOT
    sim.series = series
    sim.paint = render
    sim.save = publish


def main():
    if not __debug__:
        raise ValueError("No usar -O")
    for group in SETS:
        (ROOT / group / "clips").mkdir(parents=True, exist_ok=False)
    tic = monotonic()
    hashes = set()
    keys = set()
    with ProcessPoolExecutor(8, initializer=init) as pool:
        jobs = {
            g: [pool.submit(sim.work, (g, s)) for s in seeds]
            for g, seeds in SETS.items()
        }
        for g, futures in jobs.items():
            rows = []
            for i, f in enumerate(futures, 1):
                seed = f.result()
                for r in json.loads((ROOT / g / f"{seed}.json").read_text()):
                    assert r["key"] not in keys and r["sha"] not in hashes
                    hashes.add(r["sha"])
                    keys.add(r["key"])
                    rows.append(r)
                if i == 1 or i % 5 == 0:
                    print(g, i, round(monotonic() - tic, 1), flush=True)
            assert len(rows) == 10 * len(futures)
            publish(ROOT / f"{g}.json", rows)
            print(g, len(rows), round(monotonic() - tic, 1), flush=True)


if __name__ == "__main__":
    main()
