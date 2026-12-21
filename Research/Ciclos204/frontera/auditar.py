"""Comprobar el campo físico, la codificación y el vínculo del registro con cada MP4."""

from collections import Counter
from itertools import combinations
from pathlib import Path

import cv2 as cv
import numpy as np

from frontera204 import FOLDER, LIMIT, ROOT, SEEDS, core, design, init, series
from verificar import validate

HERE = Path(__file__).resolve().parent


def decode(paths, shape, total):
    caps = [
        cv.VideoCapture(str(p), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
        for p in paths
    ]
    first = {f"{a}{b}": None for a, b in combinations(range(4), 2)}
    try:
        assert all(
            c.isOpened()
            and abs(c.get(cv.CAP_PROP_FPS) - 30) < 1e-6
            and int(c.get(cv.CAP_PROP_FRAME_COUNT)) == total
            for c in caps
        )
        for i in range(total):
            frames = [c.read()[1] for c in caps]
            assert all(f.shape == shape for f in frames)
            for key, j in first.items():
                if j is None:
                    a, b = map(int, key)
                    if not np.array_equal(frames[a], frames[b]):
                        first[key] = i
        assert not any(c.read()[0] for c in caps)
    finally:
        for c in caps:
            c.release()
    return first


def check(seed, rows):
    assert len(rows) == 4
    camera, dose, exposure, T = design(seed)
    k0 = round(rows[0]["start"] * 30)
    clock = np.arange(-k0, 301) / 30
    states = list(series("reto", seed))
    paths = []
    out = []
    for j, ((r, h, _, _), row) in enumerate(zip(states, rows, strict=True)):
        assert row["seed"] == seed and row["slot"] == j and row["key"] == r["key"]
        assert (
            row["camera81"] == camera
            and row["tissue81"] == dose
            and row["exposure81"] == exposure
        )
        assert row["arm90"] == core.ARMS[r["arm90"]] and r[
            "schedule90"
        ] == core.schedule(seed)
        assert row["T"] == r["goal"] == (None if j else T) and r["virtual"] == T
        assert r["ceiling"] == LIMIT[j] and r["soft"] == 0.0 and r["flare"] == 0.0
        for col in (
            "crf",
            "tissue81",
            "exposure81",
            "ceiling",
            "start",
            "pressure",
            "mode",
        ):
            assert row[col] == r[col]
        for col in (
            "xy",
            "crf",
            "arm90",
            "start",
            "pressure",
            "glove",
            "law",
            "fingers",
            "condition",
            "release",
            "atten",
        ):
            assert row[col] == rows[0][col]
        path = FOLDER / "clips" / (r["key"] + ".mp4")
        assert core.digest(path) == row["sha"]
        paths.append(path)
        y, ix, w, d, _ = core.sim.fields(h, r, clock)
        assert (
            np.isfinite(y).all()
            and np.isfinite(d).all()
            and np.all(np.diff(d) <= 1e-10)
        )
        if j == 0:
            base, labels, weights, prior = y, ix, w, d
            exact = np.sort(np.r_[clock, T])
            at = float(core.sim.fields(h, r, exact)[3][np.searchsorted(exact, T)])
            assert abs(at - 0.1) < 1e-8
            cross = int(np.flatnonzero(d <= 0.1 + 1e-10)[0])
            assert (
                np.all(d[clock < T - 1e-8] > 0.1)
                and abs(clock[cross] - T) <= 1 / 30 + 1e-6
            )
        else:
            assert np.array_equal(ix, labels) and np.array_equal(w, weights)
            f = int(np.flatnonzero(abs(d - prior) > 1e-11)[0])
            assert f == row["fork"] and f > k0
            assert np.array_equal(y[:f], base[:f])
            assert (
                np.all(y[f:] == y[f])
                and np.max(abs(d[f:] - LIMIT[j])) < 1e-8
                and d.min() > 0.1
            )
        out.append(
            {
                "key": row["key"],
                "sha": row["sha"],
                "fork": row["fork"],
                "terminal": float(d[-1]),
            }
        )
    first = decode(paths, states[0][1].rest.shape, len(clock))
    return {
        "seed": seed,
        "camera": camera,
        "tissue": dose,
        "arm": rows[0]["arm90"],
        "law": rows[0]["law"],
        "T": T,
        "k0": k0,
        "cross": cross,
        "at": at,
        "clips": out,
        "first": first,
    }


def main():
    if not __debug__:
        raise RuntimeError("Ejecutar sin -O")
    init()
    rows = core.read(ROOT / "Manifiesto.json")
    assert rows == [r for s in SEEDS for r in core.read(FOLDER / f"{s}.json")]
    scenes = []
    for i, s in enumerate(SEEDS):
        scenes.append(check(s, rows[4 * i : 4 * i + 4]))
        if i % 8 == 7:
            print("manos", i + 1, flush=True)
    reasons = Counter()
    for row in rows:
        with np.load(ROOT / "registro" / (row["key"] + ".npz")) as z:
            assert z["digest"].item() == row["sha"]
            reason = z["reason"].item()
            reasons[reason] += 1
            if reason == "ok":
                assert z["raw"].shape == (39, 150, 4) and z["x"].shape == (38, 244)
                assert all(np.isfinite(z[c]).all() for c in ("raw", "onset", "x"))
                assert {"g", "h"}.issubset(z.files)
            else:
                assert reason in ("geometría", "sin seguimiento")
    result = validate(scenes)
    core.atomic(HERE / "Escenas.json", scenes)
    core.atomic(HERE / "Integridad.json", dict(**result, registro=dict(reasons)))
    print(result, reasons)


if __name__ == "__main__":
    main()
