"""Identidad, diseño y visibilidad del desenlace en el banco 520. Sin datos del lector."""

from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import json
import os

import numpy as np

import banco520 as b
from auditar502 import distribution
from huellaBanco502 import orientation, persistent

HERE = Path(__file__).resolve().parent
TAGS = ("examen", "replica", "extra")
# Últimos cuadros observables a 8,25, 8,75, 9,25 y 9,75 s. No redondear al futuro.
PREFIXES = (247, 262, 277, 292)
CLOCK = tuple(sorted((210, 225, 240, 255, 270, 285, 297, 300, *PREFIXES)))
PARTS = {
    "todas": (60, 285),
    "antes7": (60, 209),
    "7a8": (210, 239),
    "8a8.5": (240, 255),
    "despues8.5": (256, 285),
}


def classify(frame):
    return next(k for k, (a, z) in PARTS.items() if k != "todas" and a <= frame <= z)


def metadata(seed):
    cfg = b.design(seed)
    rows = b.validate(seed)
    active, stopped, empty = rows[::3]
    for key in (
        "seed",
        "start",
        "frames",
        "target",
        "other",
        "fingers",
        "neighbor_T",
        "glove",
        "light",
        "contrast",
        "motion",
    ):
        assert len({r[key] for r in rows}) == 1
    assert active["frames"] == round(active["start"] * 30) + 301
    assert empty["recovery"] is None
    assert np.array_equal(
        np.minimum(active["recovery"], stopped["limit"]), stopped["recovery"]
    )
    return rows, dict(
        seed=seed,
        tag=cfg["tag"],
        cell=cfg["cell"],
        T=active["T"],
        group=classify(round(active["T"] * 30)),
        limit=stopped["limit"],
        arm=cfg["arm"],
        **{
            k: active[k]
            for k in (
                "family",
                "light",
                "motion",
                "neighbor",
                "contrast",
                "glove",
                "fingers",
                "target",
            )
        },
    )


def zones():
    """Referencia del generador. No se consume en la extracción ni en el lector."""
    seeds = np.array([s for ids in b.GROUPS.values() for s in ids])
    chunks = []
    for seed in seeds:
        with np.load(b.ROOT / f"zonas/{seed}.npz", allow_pickle=False) as z:
            chunks.append(dict(z))
    return dict(
        seed=seeds,
        **{
            k: np.stack([c[k] for c in chunks])
            for k in ("weights", "llega", "detenida")
        },
    )


def first_crossing(values, level=0.90):
    """Primer cruce por zona, en cuadros. 301 indica censura a los diez segundos."""
    hits = values >= level - 1e-10
    return np.where(hits.any(axis=1), hits.argmax(axis=1), 301)


def compare(data, references):
    seed, w, a, d = (data[k] for k in ("seed", "weights", "llega", "detenida"))
    n = len(references)
    assert list(seed) == [ref["seed"] for ref in references]
    assert w.shape == (n, 13) and np.all(w > 0)
    np.testing.assert_allclose(w.sum(axis=-1), 1, rtol=0, atol=1e-7)
    assert a.shape == d.shape == (n, 301, 13)
    for v in (a, d):
        assert np.isfinite(v).all() and np.all(v[:, 0] == 0) and np.all(v <= 1)
        assert np.all(np.diff(v, axis=1) >= 0)
    np.testing.assert_allclose(d, np.minimum(a, d[:, -1:]), rtol=0, atol=1e-9)
    active = np.einsum("ntz,nz->nt", a, w)
    stopped = np.einsum("ntz,nz->nt", d, w)
    limit = np.array([ref["limit"] for ref in references])
    t = np.array([round(ref["T"] * 30) for ref in references])
    np.testing.assert_allclose(
        stopped, np.minimum(active, limit[:, None]), rtol=0, atol=1e-8
    )
    np.testing.assert_array_equal(first_crossing(active.round(10)), t)
    np.testing.assert_array_equal(first_crossing(stopped.round(10)), 301)
    chosen = np.array([ref["tag"] in TAGS for ref in references])
    left, right = first_crossing(a)[chosen], first_crossing(d)[chosen]
    t, w = t[chosen], w[chosen]
    at = left <= t[:, None]
    halt = right <= 300
    inside = (at * w).sum(axis=1)
    false = (halt * w).sum(axis=1)
    median = first_crossing(
        ((a[chosen] >= 0.9 - 1e-10) * w[:, None, :]).sum(axis=-1), level=0.50
    )
    known = median <= 300
    error = (median[known] - t[known]) / 30
    return dict(
        n=len(w),
        zones=int(w.size),
        reachedByT90=int(at.sum()),
        unreachedByEnd=int((left > 300).sum()),
        stoppedReaches=int(halt.sum()),
        stoppedAny=int(halt.any(axis=1).sum()),
        stoppedMajority=int((halt.sum(axis=1) >= 7).sum()),
        stoppedWeightedMajority=int((false >= 0.5).sum()),
        activeWeightedMajorityAtT90=int((inside >= 0.5).sum()),
        activeAtT90Weight=[float(x) for x in np.quantile(inside, [0, 0.5, 1])],
        stoppedFinalWeight=[float(x) for x in np.quantile(false, [0, 0.5, 1])],
        medianCrossingKnown=int(known.sum()),
        medianCrossingMAE=float(np.mean(abs(error))),
        medianCrossingHits=int(np.sum(abs(error) < 0.5)),
    )


def design():
    b.verify_identity()
    groups = {}
    references = []
    proof = sha256()
    for tag, ids in b.GROUPS.items():
        groups[tag] = []
        for seed in ids:
            rows, ref = metadata(seed)
            groups[tag].extend(rows)
            references.append(ref)
            proof.update((b.ROOT / f"meta/{seed}.json").read_bytes())
    groups["reserved"] = [r for tag in TAGS for r in groups[tag]]
    report = {tag: distribution(rows) for tag, rows in groups.items()}
    report["references"] = references
    report["proof"] = proof.hexdigest()
    for tag in groups:
        entries = [
            r
            for r in references
            if r["tag"] == tag or (tag == "reserved" and r["tag"] in TAGS)
        ]
        report[tag]["bands520"] = dict(Counter(r["group"] for r in entries))
        report[tag]["armMotion"] = dict(
            Counter(f"{r['arm']}/{r['motion']}" for r in entries)
        )
        assert (
            list(sorted(report[tag]["armMotion"].values())) == [len(entries) // 4] * 4
        )
    assert report["reserved"]["bands520"] == {
        "antes7": 6,
        "7a8": 18,
        "8a8.5": 18,
        "despues8.5": 6,
    }
    z = zones()
    for i, seed in enumerate(z["seed"]):
        rows = json.loads((b.ROOT / f"meta/{seed}.json").read_text())
        for row in (rows[0], rows[3]):
            np.testing.assert_allclose(
                z[row["case"]][i] @ z["weights"][i], row["recovery"], rtol=0, atol=1e-9
            )
    report["zones"] = compare(z, references)
    return report


def decode(x, y, frames):
    """Comparar todos los cuadros y retener el verde solo en ventanas predefinidas."""
    import cv2 as cv

    cv.setNumThreads(1)
    assert (x["case"], y["case"]) == ("llega", "detenida")
    assert x["feed"] != y["feed"]
    opening = round(x["start"] * 30)
    caps = []
    first = None
    maps = {}
    try:
        for row in (x, y):
            path = b.ROOT / "clips" / (row["key"] + ".mp4")
            assert sha256(path.read_bytes()).hexdigest() == row["sha"]
            stream = cv.VideoCapture(
                str(path), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1]
            )
            caps.append(stream)
            assert stream.isOpened() and abs(stream.get(cv.CAP_PROP_FPS) - 30) < 1e-5
        for f in range(-opening, 301):
            ok, p = caps[0].read()
            ready, q = caps[1].read()
            assert ok and ready and p.shape == q.shape
            if first is None and not np.array_equal(p, q):
                first = f
            if f in frames:
                maps[f] = p[:, :, 1].astype(np.int16) - q[:, :, 1].astype(np.int16)
        assert not any(stream.grab() for stream in caps)
    finally:
        for stream in caps:
            stream.release()
    assert set(maps) == frames
    assert x["sha"] != y["sha"] or first is None
    return first, maps


def inspect(seed):
    rows, ref = metadata(seed)
    active, stopped = rows[0], rows[3]
    split = next(
        j
        for j, (x, y) in enumerate(
            zip(active["recovery"], stopped["recovery"], strict=True)
        )
        if x != y
    )
    t = round(active["T"] * 30)
    marks = {str(k): k for k in CLOCK} | {"T90": t, "T90+0.5": t + 15}
    frames = {k + j for k in marks.values() for j in range(-4, 1)}
    assert max(frames) <= 300
    pairs = []
    for crf in b.CRFS:
        x, y = [r for r in rows if r["crf"] == crf and r["case"] != "nula"]
        first, maps = decode(x, y, frames)
        flags = None
        if crf == 0:
            raw = maps
        else:
            signature = {}
            for k in frames:
                v = orientation(raw[k], maps[k])
                signature[k] = [
                    v[q]
                    for q in ("reference", "same", "opposite", "outside", "shiftedSum")
                ]
            flags = {
                name: all(persistent([signature[k + j] for j in range(-4, 1)]))
                for name, k in marks.items()
            }
        pairs.append(
            dict(
                seed=seed,
                group=ref["group"],
                arm=ref["arm"],
                motion=ref["motion"],
                key=x["key"],
                control=y["key"],
                crf=crf,
                T=t,
                split=split,
                first=first,
                sameFile=x["sha"] == y["sha"],
                persistent=flags,
            )
        )
    return pairs


def summarize(rows):
    result = {
        "n": len(rows),
        "sameFile": sum(r["sameFile"] for r in rows),
        "beforeSplit": sum(
            r["first"] is not None and r["first"] < r["split"] for r in rows
        ),
    }
    for k in tuple(map(str, CLOCK)) + ("T90", "T90+0.5"):

        def identical(r):
            f = r["T"] if k == "T90" else r["T"] + 15 if k == "T90+0.5" else int(k)
            return r["first"] is None or r["first"] > f

        result[k] = {"identical": sum(identical(r) for r in rows)}
        if k.isdigit():
            reached = [r for r in rows if r["T"] <= int(k)]
            result[k]["reached"] = len(reached)
            result[k]["reachedIdentical"] = sum(identical(r) for r in reached)
        if rows and rows[0]["persistent"] is not None:
            result[k]["persistent"] = sum(r["persistent"][k] for r in rows)
            assert result[k]["identical"] + result[k]["persistent"] <= len(rows)
            if k.isdigit():
                result[k]["reachedPersistent"] = sum(
                    r["persistent"][k] for r in reached
                )
    if rows and rows[0]["persistent"] is not None:
        a, b = map(str, (PREFIXES[0], PREFIXES[-1]))
        result["retention"] = dict(
            Counter(
                f"{int(r['persistent'][a])}/{int(r['persistent'][b])}"
                for r in rows
                if r["T"] <= int(a)
            )
        )
    return result


def assemble(rows):
    results = {}
    for name, (lo, hi) in PARTS.items():
        results[name] = {}
        for crf in b.CRFS:
            g = [r for r in rows if r["crf"] == crf and lo <= r["T"] <= hi]
            by_motion = {
                f"{a}/{m}": summarize(
                    [r for r in g if r["arm"] == a and r["motion"] == m]
                )
                for a in (0, 2)
                for m in (0, 1)
            }
            results[name][str(crf)] = summarize(g) | {"armMotion": by_motion}
    return results


def main():
    if not __debug__:
        raise RuntimeError("Se requieren las aserciones")
    record = design()
    np.savez_compressed(HERE / "Zonas520.npz", **zones())
    print(record["zones"], flush=True)
    (HERE / "Auditoria520.json").write_text(
        json.dumps(record, indent=2, allow_nan=False) + "\n"
    )
    print(record["reserved"]["bands520"], record["reserved"]["files"], flush=True)
    seeds = [s for tag in TAGS for s in b.GROUPS[tag]]
    rows = []
    with ProcessPoolExecutor(int(os.getenv("CAP_AUDIT", "2"))) as workers:
        for n, triple in enumerate(workers.map(inspect, seeds), 1):
            rows.extend(triple)
            if n % 4 == 0:
                print(n, flush=True)
    assert len(rows) == 144
    assert (
        len(set(r["key"] for r in rows))
        == len(set(r["control"] for r in rows))
        == len(rows)
    )
    out = dict(
        proof=record["proof"], fps=30, frames=CLOCK, pairs=rows, groups=assemble(rows)
    )
    (HERE / "Colisiones520.json").write_text(
        json.dumps(out, separators=(",", ":"), allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
