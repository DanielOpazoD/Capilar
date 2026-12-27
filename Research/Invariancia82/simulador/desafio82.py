"""Desafío independiente. Contrastar brillo y cambio cromático a ambos lados del cruce."""

import json
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path

import numpy as np
from banco51 import transport

from integridad82 import pickup
from peliculas82 import ROOT, SAVE, SETS, check_prefix, gen, render, sim

NAME = "desafio"
HOME = ROOT / NAME
SEEDS = range(3700001, 3700025)
REPORT = Path(__file__).with_name("Desafio.json")


def design(seed):
    assert seed in SEEDS
    i = seed - SEEDS.start
    camera = "examen" if i < 12 else "replica"
    # Dos manos por cámara, amplitud y banda. Las dosis no dependen del tiempo sorteado.
    slot = int(np.random.default_rng([i // 6, 820]).permutation(6)[i % 6])
    up = (i // 6) % 2
    tissue = (2.0, 3.25, 4.5)[slot % 3] if up else 1.0
    exposure = (0.88, 1.16, 1.48, 1.8, 2.1)[(slot + i // 12) % 5] if up else 1.0
    rng = np.random.default_rng([seed, 8263])
    T = float(rng.uniform(*((4, 6), (6, 8), (8, 9.5))[i % 3]))
    onset = min(9.10, T + float(rng.uniform(-0.20, 0.10)))
    width = min(10.0 - onset, float(rng.uniform(0.55, 1.75)))
    strength = float(rng.uniform(0.11, 0.31))
    return camera, tissue, exposure, T, (onset, width, strength)


def series(group, seed):
    assert group == NAME
    camera, A, E, T, pulse = design(seed)
    pair = list(gen.banco.series(camera, seed))[2:4]
    for j in range(6):
        base, h, stage, amp = pair[j % 2]
        r = dict(
            base, tissue81=A, exposure81=E, virtual=T, goal=T if j % 2 == 0 else None
        )
        r["key"] = sha256(f"82/{group}/{seed}/{j}".encode()).hexdigest()[:24]
        if j % 2 == 0:
            r.update(mode="completa", ceiling=0.0, flare=0.0, duration=1.0)
        if j >= 2:
            r.update(mode="brillo" if j < 4 else "optico", artifact82=pulse)
        yield r, h, stage, amp


def verify(seed, rows):
    camera, A, E, T, pulse = design(seed)
    assert len(rows) == 6
    profiles = []
    paths = []
    for j, ((r, h, stage, amp), d) in enumerate(
        zip(series(NAME, seed), rows, strict=True)
    ):
        assert (
            d["seed"],
            d["key"],
            d["T"],
            d["case"],
            d["mode"],
            d["condition"],
            d["amplitude"],
        ) == (seed, r["key"], r["goal"], r["case"], r["mode"], stage, amp)
        assert all(
            d[k] == rows[0][k]
            for k in (
                "xy",
                "start",
                "law",
                "rate",
                "pulse",
                "condition",
                "amplitude",
                "crf",
                "glove",
                "auto",
                "pressure",
                "release",
                "fingers",
                "atten",
            )
        )
        path = HOME / "clips" / (d["key"] + ".mp4")
        assert sha256(path.read_bytes()).hexdigest() == d["sha"]
        paths.append(path)
        k0 = round(30 * r["start"])
        t = np.arange(-k0, 301) / 30
        y, ix, w, deficit, crossing = sim.fields(h, r, t)
        assert crossing == d["T"] == (T if j % 2 == 0 else None)
        profiles.append((y, ix, w, deficit))
        if not j:
            peak = round(30 * (pulse[0] + pulse[1] / 2))
            pos = sim.material(h, r)[0][0]
            center = transport(r, peak / 30.0) @ np.r_[pos, 1.0]
            samples = []
        samples.append(pickup(path, k0 + peak, center))
        d.update(
            index82=j,
            camera81=camera,
            tissue81=A,
            exposure81=E,
            paired82=rows[j ^ 1]["key"],
            artifactStart82=pulse[0] if j >= 2 else None,
            artifactDuration82=pulse[1] if j >= 2 else None,
            artifactStrength82=pulse[2] if j >= 2 else None,
        )
        if j >= 2:
            assert r["artifact82"] == pulse
            for a, b in zip(profiles[j % 2], profiles[j], strict=True):
                np.testing.assert_array_equal(a, b)
            n = k0 + int(30 * pulse[0]) + 1
            d.update(
                clean82=rows[j % 2]["key"],
                protectedLightFrames82=n,
                firstLightDifference82=check_prefix(paths[j % 2], path, n),
                deltaRGB82=(samples[j] - samples[j % 2]).tolist(),
            )
        if j % 2:
            n = int(np.flatnonzero(abs(deficit - profiles[j - 1][3]) > 1e-11)[0])
            assert n == rows[1]["fork"] and d["fork"] in (None, n)
            for k in (1, 2):
                np.testing.assert_array_equal(profiles[j - 1][k], profiles[j][k])
            np.testing.assert_allclose(y[:n], profiles[j - 1][0][:n], rtol=0, atol=1e-9)
            d.update(
                fork=n,
                protectedFrames82=n,
                firstDifference82=check_prefix(paths[j - 1], path, n),
            )
    return rows


def publish(file, rows):
    if file.stem.isdecimal():
        verify(int(file.stem), rows)
    part = file.with_suffix(".part")
    SAVE(part, rows)
    part.replace(file)


def init():
    sim.pool_init()
    sim.ROOT, sim.paint, sim.series, sim.save = ROOT, render, series, publish


def read(file):
    return json.loads(file.read_text())


def main(generate):
    seen = set()
    hashes = set()
    for group in SETS:
        bank = read(ROOT / f"{group}.json")
        assert not set(SEEDS).intersection(d["seed"] for d in bank)
        seen.update(d["key"] for d in bank)
        hashes.update(d["sha"] for d in bank)
    assert len(hashes) == len(seen) == 2100
    if generate:
        assert not (ROOT / f"{NAME}.json").exists()
        (HOME / "clips").mkdir(exist_ok=False, parents=True)
        with ProcessPoolExecutor(4, initializer=init) as pool:
            for seed in pool.map(sim.work, [(NAME, s) for s in SEEDS]):
                print(seed, flush=True)
    merged = []
    for seed in SEEDS:
        rows = read(HOME / f"{seed}.json")
        if not generate:
            assert verify(seed, [dict(r) for r in rows]) == rows
        for r in rows:
            assert r["sha"] not in hashes and r["key"] not in seen
            hashes.add(r["sha"])
            seen.add(r["key"])
        merged.extend(rows)
    assert len(merged) == 144
    cells = Counter(
        (r["camera81"], r["tissue81"] > 1, 4 if r["T"] < 6 else 6 if r["T"] < 8 else 8)
        for r in merged[::6]
    )
    assert len(cells) == 12 and set(cells.values()) == {2}
    file = ROOT / f"{NAME}.json"
    if generate:
        publish(file, merged)
    assert read(file) == merged
    summary = dict(
        hands=len(SEEDS),
        videos=len(merged),
        manifest=sha256(file.read_bytes()).hexdigest(),
        cells=len(cells),
        handsPerCell=2,
    )
    for j in range(2, 6):
        q = np.array([r["deltaRGB82"] for r in merged[j::6]])
        summary[str(j)] = dict(
            medianRGB=np.median(q, axis=0).tolist(),
            direction=int((q[:, 1] * (1 if j < 4 else -1) > 0).sum()),
        )
    for kind, suffix in [("perfusion", ""), ("light", "Light")]:
        field = "first" + suffix + "Difference82"
        clips = [r for r in merged if field in r]
        rec = dict(
            n=len(clips),
            early=sum(r[field] < r["protected" + suffix + "Frames82"] for r in clips),
            invisible=sum(r[field] >= round(30 * r["start"]) + 301 for r in clips),
        )
        assert rec["n"] == (72 if kind == "perfusion" else 96) and rec["early"] == 0
        summary[kind] = rec
    if generate:
        REPORT.write_text(json.dumps(summary, indent=1) + "\n")
    assert read(REPORT) == summary
    print(summary)


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("No usar -O")
    main("--verificar" not in sys.argv)
