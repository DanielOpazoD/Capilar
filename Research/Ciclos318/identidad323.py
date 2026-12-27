"""Comprobar si el MP4 o los píxeles permiten distinguir cruce y detención. Solo auditoría."""

import base64
import csv
import hashlib
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parents[1] / "build/ciclos318"
BANKS = ("examen", "confirmacion", "frontera")
TABLE = ROOT / "Identidad323.csv"
DOC = ROOT / "Indistinguibles323.json"


def pairs():
    for bank in BANKS:
        folder = BASE / bank / "reto"
        deadline = time.monotonic() + 3600
        while len(list((folder.parent / "audit").glob("*.json"))) < 96:
            if time.monotonic() > deadline:
                raise TimeoutError(bank)
            time.sleep(2)
        for p in sorted(folder.glob("26*.json")):
            rows = json.loads(p.read_text())
            assert len(rows) == 8
            for a, b in zip(rows[::2], rows[1::2], strict=True):
                assert a["T"] and b["T"] is None and a["paired82"] == b["key"]
                assert all(
                    a[k] == b[k] for k in ["arm90", "start", "fps", "seed", "crf"]
                )
                yield bank, a, b


def measure(job):
    import cv2 as cv

    cv.setNumThreads(1)
    bank, a, b = job
    clips = [BASE / bank / "reto/clips" / (r["key"] + ".mp4") for r in (a, b)]
    data = [path.read_bytes() for path in clips]
    for r, d in zip((a, b), data, strict=True):
        assert hashlib.sha256(d).hexdigest() == r["sha"]
    opt = [cv.CAP_PROP_N_THREADS, 1] if hasattr(cv, "CAP_PROP_N_THREADS") else []
    u, v = [cv.VideoCapture(str(path), cv.CAP_FFMPEG, opt) for path in clips]
    try:
        assert u.isOpened() and v.isOpened()
        total = int(u.get(cv.CAP_PROP_FRAME_COUNT))
        assert int(v.get(cv.CAP_PROP_FRAME_COUNT)) == total and total > 0
        first = None
        n = m = changed = 0
        end = 0
        for _ in range(total):
            ok, x = u.read()
            ok2, y = v.read()
            assert ok and ok2 and x.shape == y.shape
            ts = u.get(cv.CAP_PROP_POS_MSEC) / 1000
            assert abs(ts - v.get(cv.CAP_PROP_POS_MSEC) / 1000) < 1e-6
            dt = ts - a["start"]
            l1 = cv.norm(x, y, cv.NORM_L1)
            if l1:
                changed += 1
                if first is None:
                    first = dt
            if 0 <= dt <= 9.9 + 1e-7:
                n += x.size
                m += l1
                end = dt
        assert n and end > 9.8
    finally:
        u.release()
        v.release()
    return {
        "bank": bank,
        "seed": a["seed"],
        "arm": a["arm90"],
        "event": a["key"],
        "control": b["key"],
        "T": a["T"],
        "ceiling": b["ceiling"],
        "crf": a["crf"],
        "identical": int(data[0] == data[1]),
        "frames": total,
        "changed": changed,
        "first": first,
        "mean": m / n,
    }


def export():
    with ProcessPoolExecutor(2) as pool:
        rows = []
        for i, r in enumerate(pool.map(measure, pairs()), 1):
            rows.append(r)
            if i % 96 == 0:
                print(i, flush=True)
    assert len(rows) == 1152
    evidence = {}
    for r in rows:
        if not r["identical"]:
            continue
        for label in ("event", "control"):
            dst = BASE / r["bank"] / "reto/clips" / (r[label] + ".mp4")
            evidence[r[label]] = base64.b64encode(dst.read_bytes()).decode()
    DOC.write_text(json.dumps(evidence, indent=2) + "\n")
    with TABLE.open("w", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def audit():
    with TABLE.open() as f:
        rows = list(csv.DictReader(f))
    clips = json.loads(DOC.read_text())
    assert (
        len(rows) == 1152
        and len({r[k] for r in rows for k in ["event", "control"]}) == 2304
    )
    out = {}
    for k in BANKS:
        v = [r for r in rows if r["bank"] == k]
        assert len(v) == 384
        out[k] = {
            "pairs": len(v),
            "identical": sum(int(r["identical"]) for r in v),
            "decodedEqual": sum(int(r["changed"]) == 0 for r in v),
            "equalWindow": sum(float(r["mean"]) == 0 for r in v),
            "differBeforeRelease": sum(
                bool(r["first"]) and float(r["first"]) < 0 for r in v
            ),
            "medianMAE": float(np.median([float(r["mean"]) for r in v])),
        }
    proofs = []
    for r in rows:
        if not int(r["identical"]):
            continue
        a, b = [
            base64.b64decode(clips[r[k]], validate=True) for k in ["event", "control"]
        ]
        assert a == b and int(r["changed"]) == 0 and float(r["mean"]) == 0
        proofs.append(r | {"sha256": hashlib.sha256(a).hexdigest(), "bytes": len(a)})
    assert len(clips) == len(proofs) * 2
    out["proofs"] = proofs
    print(out)
    (ROOT / "Identidad323.json").write_text(
        json.dumps(out, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    if "--exportar" in sys.argv:
        export()
    audit()
