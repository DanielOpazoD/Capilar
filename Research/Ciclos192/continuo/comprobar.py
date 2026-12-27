"""Verificar cinética, etiquetas y fotogramas de cada pareja sin evaluar predicciones."""

import sys
import time
from collections import Counter
from pathlib import Path

import cv2 as cv
import numpy as np

HERE = Path(__file__).resolve().parent


def first_difference(paths, shape, total):
    caps = [
        cv.VideoCapture(str(p), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
        for p in paths
    ]
    diff = total
    try:
        assert all(
            cap.isOpened()
            and abs(cap.get(cv.CAP_PROP_FPS) - 30) < 1e-6
            and int(cap.get(cv.CAP_PROP_FRAME_COUNT)) == total
            for cap in caps
        )
        for i in range(total):
            x, y = (cap.read()[1] for cap in caps)
            assert x.shape == y.shape == shape
            if diff == total and not np.array_equal(x, y):
                diff = i
        assert not any(cap.read()[0] for cap in caps)
    finally:
        for cap in caps:
            cap.release()
    return diff


def check(module, seed):
    core = module.core
    m = core.read(module.FOLDER / f"{seed}.json")
    states = list(module.series("reto", seed))
    assert len(m) == len(states) == 4
    reports = []
    for g in range(2):
        p, n = states[2 * g : 2 * g + 2]
        rows = m[2 * g : 2 * g + 2]
        expected = module.plan(seed)[3]
        clock = np.arange(-round(rows[0]["start"] * 30), 301) / 30
        assert rows[0]["T"] == p[0]["goal"] and n[0]["goal"] == rows[1]["T"] == None
        assert p[0]["virtual"] == n[0]["virtual"] == p[0]["goal"]
        for (r, h, stage, amp), record in zip((p, n), rows):
            assert r["arm90"] == expected and core.ARMS[expected] == record["arm90"]
            assert r["key"] == record["key"] and r["law61"] == record["law"]
            assert r["schedule90"] == core.schedule(seed)
            for col in ("start", "ceiling", "mode", "tissue81", "exposure81", "crf"):
                assert r[col] == record[col]
            for col in (
                "camera81",
                "arm90",
                "tissue81",
                "exposure81",
                "crf",
                "glove",
                "pressure",
                "start",
                "condition",
                "xy",
                "fingers",
            ):
                assert record[col] == m[0][col]
        curves = [core.sim.fields(h, r, clock) for r, h, _, _ in (p, n)]
        for j in (1, 2):
            np.testing.assert_array_equal(curves[0][j], curves[1][j])
        d, e = [a[3] for a in curves]
        target = rows[0]["T"]
        i = int(np.flatnonzero(d <= 0.1 + 1e-10)[0])
        assert (
            np.all(d[clock < target - 1e-7] > 0.1)
            and abs(clock[i] - target) < 1 / 30 + 1e-6
        )
        assert np.isfinite(d).all() and np.isfinite(e).all() and e.min() > 0.1
        fork = int(np.flatnonzero(abs(d - e) > 1e-11)[0])
        assert fork == rows[1]["fork"] and fork > round(rows[0]["start"] * 30)
        np.testing.assert_allclose(
            curves[0][0][:fork], curves[1][0][:fork], atol=1e-9, rtol=0
        )
        paths = [module.FOLDER / "clips" / (r["key"] + ".mp4") for r in rows]
        assert all(core.digest(path) == r["sha"] for path, r in zip(paths, rows))
        first = first_difference(paths, p[1].rest.shape, len(clock))
        assert first >= fork, (seed, g, first, fork)
        reports.append(
            {
                "seed": seed,
                "group": g,
                "fork": fork,
                "first": first if first < len(clock) else None,
                "delay": clock[i] - target,
                "negativeMinimum": float(e.min()),
            }
        )
    return reports


def audit(mode):
    if mode == "transferencia":
        import transferencia as module
    else:
        assert mode == "continuo"
        import generar as module
    module.init()
    records = []
    limit = time.monotonic() + 1800
    for i, s in enumerate(module.SEEDS, 1):
        while not (module.FOLDER / f"{s}.json").exists():
            if time.monotonic() > limit:
                raise TimeoutError(s)
            time.sleep(2)
        records.extend(check(module, s))
        if i % 12 == 0:
            print(mode, i, flush=True)
    rows = [
        r for s in module.SEEDS for r in module.core.read(module.FOLDER / f"{s}.json")
    ]
    assert len({r["key"] for r in rows}) == len(rows)
    cells = Counter((r["camera81"], r["arm90"], r["tissue81"] > 1) for r in rows[::4])
    assert len(cells) == 16 and len(set(cells.values())) == 1
    report = {
        "videos": len(rows),
        "hands": len(rows) // 4,
        "pairs": len(records),
        "unique": len({r["sha"] for r in rows}),
        "identical": sum(r["first"] is None for r in records),
        "firstBeforeFork": 0,
        "smallestControlDeficit": min(r["negativeMinimum"] for r in records),
        "maxFrameLag": max(r["delay"] for r in records),
        "perCell": min(cells.values()),
    }
    if mode == "transferencia":
        assert all(r["T"] == s["T"] for r, s in zip(rows[::4], rows[2::4]))
        assert (
            np.histogram([r["T"] for r in rows[::4]], range=(4, 9), bins=48)[0].tolist()
            == [1] * 48
        )
        for g in (0, 1):
            vals = [r["shape"] for r in rows[2 * g :: 4]]
            assert len(set(vals)) == 48
            report[module.NAMES[g]] = [min(vals), max(vals)]
    module.core.atomic(module.ROOT / "Comparacion.json", records)
    module.core.atomic(HERE / f"Integridad-{mode}.json", report)
    print(report)


if __name__ == "__main__":
    assert __debug__
    audit(sys.argv[1])
