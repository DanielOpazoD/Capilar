"""MP4 del 197. Las condiciones y referencias únicamente se usan para auditar la extracción."""

import hashlib
import json
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from campo168 import extra

import causal198 as c

HERE = Path(__file__).resolve().parent
BUILD = HERE.parents[2] / "build"
OUT = BUILD / "ciclos198/registro"
BANK = BUILD / "ciclos192/banco/estres"
AXES = {
    "perfusion": ((0, 1), (2, 3), (4, 5), (6, 7)),
    "light": ((0, 2), (1, 3), (4, 6), (5, 7)),
    "camera": ((0, 4), (1, 5), (2, 6), (3, 7)),
}


def read(path):
    return json.loads(path.read_text())


def select():
    rows = read(BANK / "reto.json")
    records = read(BANK / "registros.json")
    reports = read(BANK / "intervencion.json")["details"]
    # Tres posiciones fijas entre las 24 manos de cada cámara por nivel de contraste.
    counter = Counter()
    out = []
    interventions = []
    for i, r in enumerate(reports):
        m = rows[i * 8]
        cell = (m["camera81"], m["tissue81"] > 1)
        counter[cell] += 1
        if counter[cell] not in (1, 11, 21):
            continue
        interventions.append(r)
        for a, b in zip(
            rows[i * 8 : i * 8 + 8], records[i * 8 : i * 8 + 8], strict=True
        ):
            assert a["key"] == b["key"] and a["seed"] == r["seed"]
            out.append(
                {
                    "key": a["key"],
                    "seed": a["seed"],
                    "slot": b["slot"],
                    "sha": a["sha"],
                    "start": a["start"],
                    "idx": b["idx"],
                    "onset": b["onset"],
                }
            )
    assert len(out) == 96
    return out, interventions


def centers(p):
    return c.atlas80.locations(p)[1:, 0]


def individual(key):
    path = BANK / "reto/clips" / (key + ".mp4")
    start = time.perf_counter()
    t, x = c.atlas80.decode(path)
    state, reason = c.seguimiento(t, x)
    if state is None:
        return {"reason": reason, "ms": round((time.perf_counter() - start) * 1000, 2)}
    seg, p, y, z, _vis = state
    raw = c.atlas80.extract(path, seg, p)
    elapsed = time.perf_counter() - start
    direct = centers(p)
    dragged = centers(c.coordenadas(y, z, "arrastre"))
    error = np.linalg.norm(direct - dragged, axis=1)
    np.savez(OUT / (key + ".npz"), raw=raw, centers=direct, dragged=dragged)

    def movement(v):
        d = np.linalg.norm(np.diff(v, axis=0), axis=1)
        return {
            "path": float(d.sum()),
            "maxStep": float(d.max()),
            "end": float(np.linalg.norm(v[-1] - v[0])),
        }

    return {
        "reason": "ok",
        "ms": round(1000 * elapsed, 2),
        "origin": seg["start"],
        "confirmation": seg["confirmed"] - seg["start"],
        "direct": movement(direct),
        "dragged": movement(dragged),
        "endDifference": float(error[-1]),
        "maximumDifference": float(error.max()),
    }


def compare(rows, reports, results):
    old = np.load(BANK / "x.npy", mmap_mode="r")[:, :, 178:]
    d = {}
    for row, res in zip(rows, results, strict=True):
        if res["reason"] != "ok":
            continue
        with np.load(OUT / (row["key"] + ".npz")) as f:
            d[row["key"]] = extra(f["raw"][None])[0]
    counts = {}
    for axis, slots in AXES.items():
        modes = {}
        for mode in ["original", "causal"]:
            sizes = Counter(
                {
                    k: 0
                    for k in (
                        "pairs",
                        "missing",
                        "originsDiffer",
                        "comparable",
                        "closedBeforeChange",
                        "differentBeforePixels",
                        "noWindow",
                    )
                }
            )
            maxdiff = 0.0
            for i, report in enumerate(reports):
                for j, (a, b) in enumerate(slots):
                    sizes["pairs"] += 1
                    r, s = rows[8 * i + a], rows[8 * i + b]
                    frame = report["firstDifference"][axis][j]
                    if mode == "original":
                        if any(v["idx"] is None for v in (r, s)):
                            sizes["missing"] += 1
                            continue
                        xa, xb = old[r["idx"]], old[s["idx"]]
                        ta, tb = r["onset"], s["onset"]
                    else:
                        if any(v["key"] not in d for v in (r, s)):
                            sizes["missing"] += 1
                            continue
                        xa, xb = d[r["key"]], d[s["key"]]
                        ta, tb = (
                            results[8 * i + a]["origin"],
                            results[8 * i + b]["origin"],
                        )
                    if ta != tb:
                        sizes["originsDiffer"] += 1
                        continue
                    valid = ta + c.CLOSE <= frame / 30 + 1e-8
                    if not valid.any():
                        sizes["noWindow"] += 1
                        continue
                    sizes["comparable"] += 1
                    sizes["closedBeforeChange"] += int(valid.sum())
                    delta = float(abs(xa[valid] - xb[valid]).max())
                    maxdiff = max(maxdiff, delta)
                    sizes["differentBeforePixels"] += int(delta > 0)
            modes[mode] = dict(sizes, maxDifference=maxdiff)
        counts[axis] = modes
    return counts


def run():
    rows, reports = select()
    OUT.mkdir(exist_ok=True, parents=True)
    for r in rows:
        assert (
            hashlib.sha256(
                (BANK / "reto/clips" / (r["key"] + ".mp4")).read_bytes()
            ).hexdigest()
            == r["sha"]
        )
    start = time.perf_counter()
    results = []
    with ProcessPoolExecutor(3) as pool:
        for z in pool.map(individual, [r["key"] for r in rows]):
            results.append(z)
            if len(results) % 8 == 0:
                print(
                    len(results),
                    dict(Counter(r["reason"] for r in results)),
                    flush=True,
                )
    duration = time.perf_counter() - start
    counts = compare(rows, reports, results)
    ok = [r for r in results if r["reason"] == "ok"]

    def stats(x):
        return dict(
            zip(["median", "p95", "max"], np.quantile(x, [0.5, 0.95, 1]).tolist())
        )

    info = {
        "videos": len(rows),
        "hands": len(reports),
        "processors": 3,
        "seconds": duration,
        "counts": dict(Counter(r["reason"] for r in results)),
        "originalTracked": sum(r["idx"] is not None for r in rows),
        "ms": stats([r["ms"] for r in ok]),
        "latency": stats([r["confirmation"] for r in ok]),
        "errorStart": stats(
            [
                abs(y["origin"] - x["start"])
                for x, y in zip(rows, results)
                if y["reason"] == "ok"
            ]
        ),
        "comparison": counts,
        "endDifference": stats([r["endDifference"] for r in ok]),
        "maximumDifference": stats([r["maximumDifference"] for r in ok]),
    }
    for mode in ("direct", "dragged"):
        info[mode] = {
            name: stats([r[mode][name] for r in ok])
            for name in ["path", "maxStep", "end"]
        }
    info["cases"] = [dict(a, **b) for a, b in zip(rows, results, strict=True)]
    (OUT / "Contraste.json").write_text(
        json.dumps(info, indent=2, allow_nan=False) + "\n"
    )
    print({k: v for k, v in info.items() if k != "cases"})


if __name__ == "__main__":
    run()
