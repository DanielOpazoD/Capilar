"""Auditoría posterior de señales. Recalcular los resultados desde codecSenal330.csv con Python."""

import csv
import hashlib
import json
import math
import statistics
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEST = ROOT.parents[1] / "build/ciclos330/codec"
TABLE = ROOT / "codecSenal330.csv"
REPORT = ROOT / "codecSenal330.json"
FORMATS = ("mp4", "rgb")


def compare(pair):
    import cv2 as cv

    cv.setNumThreads(1)
    a, b = pair
    assert (
        a["T"]
        and b["T"] is None
        and b["paired82"] == a["key"]
        and a["paired82"] == b["key"]
    )
    assert all(
        a[k] == b[k]
        for k in (
            "seed",
            "arm",
            "start",
            "format",
            "crf",
            "fps",
            "glove",
            "camera",
            "contrast",
            "moment",
        )
    )
    raw = [hashlib.sha256() for _ in pair]
    caps = []
    for record in pair:
        p = DEST / "reto/clips" / (record["key"] + ".mp4")
        assert (
            record["bytes"] == p.stat().st_size
            and hashlib.sha256(p.read_bytes()).hexdigest() == record["sha"]
        )
        cap = cv.VideoCapture(str(p), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
        assert cap.isOpened()
        caps.append(cap)
    v, w = caps
    start = round(a["start"] * 30)
    assert a["fps"] == 30 and abs(start - 30 * a["start"]) < 1e-6
    total = start + 301
    assert all(
        c.get(cv.CAP_PROP_FPS) == 30 and c.get(cv.CAP_PROP_FRAME_COUNT) == total
        for c in caps
    )
    first = first_window = None
    diff = visible = max_level = 0
    try:
        for j in range(total):
            ok, x = v.read()
            ok2, y = w.read()
            assert ok and ok2 and x.shape == y.shape
            assert all(abs(c.get(cv.CAP_PROP_POS_MSEC) * 0.03 - j) < 1e-3 for c in caps)
            if a["format"] == "rgb":
                for h, im in zip(raw, (x, y), strict=True):
                    h.update(cv.cvtColor(im, cv.COLOR_BGR2RGB))
            maximum = int(cv.norm(x, y, cv.NORM_INF))
            if maximum > 0:
                diff += 1
                if first is None:
                    first = j - start
                if start <= j <= start + 297:
                    if first_window is None:
                        first_window = j - start
                    visible += 1
                    max_level = max(max_level, maximum)
        assert not v.read()[0] and not w.read()[0]
        if a["format"] == "rgb":
            assert all(
                h.hexdigest() == r["raw"] for h, r in zip(raw, pair, strict=True)
            )
    finally:
        for cap in caps:
            cap.release()
    return {
        "format": a["format"],
        "seed": a["seed"],
        "arm": a["arm"],
        "camera": a["camera"],
        "moment": a["moment"],
        "glove": int(a["glove"]),
        "contrast": a["contrast"],
        "event": a["key"],
        "control": b["key"],
        "sourceEvent": a["sourceKey"],
        "sourceControl": b["sourceKey"],
        "rawEvent": a["raw"],
        "rawControl": b["raw"],
        "T": a["T"],
        "ceiling": b["ceiling"],
        "nativeCRF": a["crf"],
        "frames": total,
        "bytesEvent": a["bytes"],
        "bytesControl": b["bytes"],
        "sameBytes": int(a["sha"] == b["sha"]),
        "samePixels": int(diff == 0),
        "firstFrame": first,
        "firstWindow": first_window,
        "changed": diff,
        "changedWindow": visible,
        "maxWindow": max_level,
    }


def export():
    data = json.loads((DEST / "reto.json").read_text())
    assert len(data) == 384
    with ProcessPoolExecutor(2) as pool:
        pairs = []
        for i, record in enumerate(
            pool.map(compare, zip(data[::2], data[1::2], strict=True)), 1
        ):
            pairs.append(record)
            if i % 48 == 0:
                print(i, flush=True)
    with TABLE.open("w", newline="") as f:
        w = csv.DictWriter(f, pairs[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(pairs)


def timeline(pairs):
    # Primera diferencia de píxel en el intervalo cerrado [retirada, fin].
    # Todos los pares siguen en el denominador aunque nunca difieran.
    result = {}
    for name, later in (("below8", False), ("from8", True)):
        rows = [r for r in pairs if (float(r["T"]) >= 8) == later]
        assert len(rows) == 48
        result[name] = {
            "count": len(rows),
            "sameThrough": {
                f"{j / 30:.1f}": sum(
                    r["firstWindow"] is None or r["firstWindow"] > j for r in rows
                )
                for j in (225, 240, 255, 270, 297)
            },
        }
    return result


def audit():
    with TABLE.open() as f:
        rows = list(csv.DictReader(f))
    assert (
        len(rows) == 192
        and len({r[k] for r in rows for k in ("event", "control")}) == 384
    )
    grouped = defaultdict(dict)
    for r in rows:
        for k in (
            "sameBytes",
            "samePixels",
            "changed",
            "changedWindow",
            "maxWindow",
            "bytesEvent",
            "bytesControl",
            "frames",
            "seed",
        ):
            r[k] = int(r[k])
        r["firstFrame"] = int(r["firstFrame"]) if r["firstFrame"] else None
        r["firstWindow"] = int(r["firstWindow"]) if r["firstWindow"] else None
        assert (r["firstWindow"] is None) == (r["changedWindow"] == 0)
        if r["firstWindow"] is not None:
            assert 0 <= r["firstWindow"] <= 297
            assert r["firstFrame"] == r["firstWindow"] or r["firstFrame"] < 0
        assert bool(r["samePixels"]) == (r["firstFrame"] is None) == (r["changed"] == 0)
        assert not r["sameBytes"] or r["samePixels"]
        assert 0 <= r["changedWindow"] <= r["changed"] <= r["frames"]
        assert (r["changedWindow"] == 0) == (r["maxWindow"] == 0)
        assert 0 <= r["maxWindow"] <= 255
        assert 7.5 <= float(r["T"]) < 8.5 and float(r["ceiling"]) > 0.1
        grouped[r["seed"]][r["format"]] = r
    assert set(grouped) == set(range(27800001, 27800097))
    for group in grouped.values():
        assert set(group) == set(FORMATS)
        for field in (
            "sourceEvent",
            "sourceControl",
            "rawEvent",
            "rawControl",
            "T",
            "ceiling",
            "arm",
            "camera",
            "moment",
            "glove",
            "contrast",
            "frames",
            "nativeCRF",
        ):
            assert len({r[field] for r in group.values()}) == 1
        rgb = group["rgb"]
        assert (rgb["rawEvent"] == rgb["rawControl"]) == bool(rgb["samePixels"])
    report = {}
    for k in FORMATS:
        pairs = [group[k] for group in grouped.values()]
        cells = Counter((r["arm"], int((float(r["T"]) - 7.5) * 4)) for r in pairs)
        assert len(cells) == 16 and set(cells.values()) == {6}
        for column, n in (("camera", 3), ("contrast", 3), ("moment", 2)):
            counts = Counter(
                (
                    r["arm"],
                    int((float(r["T"]) - 7.5) * 4),
                    float(r["contrast"]) > 1 if column == "contrast" else r[column],
                )
                for r in pairs
            )
            assert set(counts.values()) == {n}
        unique = [r for r in pairs if r["firstFrame"] is not None]
        delay = [r["firstFrame"] - math.ceil(float(r["T"]) * 30) for r in unique]
        gap = [
            r["firstFrame"] - grouped[r["seed"]]["rgb"]["firstFrame"]
            for r in unique
            if grouped[r["seed"]]["rgb"]["firstFrame"] is not None
        ]
        report[k] = {
            "pairs": len(pairs),
            "sameBytes": sum(r["sameBytes"] for r in pairs),
            "samePixels": sum(r["samePixels"] for r in pairs),
            "sameWindow": sum(r["changedWindow"] == 0 for r in pairs),
            "timeline": timeline(pairs),
            "different": len(unique),
            "beforeRelease": sum(r["firstFrame"] <= 0 for r in unique),
            "afterFirstPossible": sum(d > 0 for d in delay),
            "afterHalf": sum(d > 15 for d in delay),
            "maxFramesAfter": max(delay, default=None),
            "medianFramesFromRGB": statistics.median(gap) if gap else None,
            "medianChangedInWindow": statistics.median(
                r["changedWindow"] for r in pairs
            ),
            "medianBytes": statistics.median(
                r[c] for r in pairs for c in ("bytesEvent", "bytesControl")
            ),
            "unresolved": [
                {
                    "seed": r["seed"],
                    "event": r["event"],
                    "control": r["control"],
                    "T": float(r["T"]),
                    "stop": 1 - float(r["ceiling"]),
                    "sameBytes": bool(r["sameBytes"]),
                    "samePixels": bool(r["samePixels"]),
                }
                for r in pairs
                if not r["changedWindow"]
            ],
        }
        print(k, report[k])
    REPORT.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Se requieren aserciones")
    if "--exportar" in sys.argv:
        export()
    audit()
