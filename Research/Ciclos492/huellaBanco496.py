"""Diagnóstico de orientación y localización de diferencias entre dos desenlaces RGB.

Esta prueba usa la pareja y el instante verdaderos. Está fuera del lector.
"""

import json
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from statistics import median

import numpy as np

from banco496 import CRFS, GROUPS, ROOT
from colisiones496 import HERE, TAGS

OFFSETS = (0, 15, 30, 45)
WINDOW = 5
TRACE = tuple(range(1 - WINDOW, OFFSETS[-1] + 1))


def read_green(row, frames):
    import cv2 as cv

    path = ROOT / "clips" / (row["key"] + ".mp4")
    assert sha256(path.read_bytes()).hexdigest() == row["sha"]
    cap = cv.VideoCapture(str(path), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
    try:
        assert cap.isOpened() and abs(cap.get(cv.CAP_PROP_FPS) - 30) < 1e-5
        assert round(cap.get(cv.CAP_PROP_FRAME_COUNT)) == row["frames"]
        selected = set(frames)
        x = []
        for i in range(max(selected) + 1):
            assert cap.grab()
            if i in selected:
                ok, image = cap.retrieve()
                assert ok and round(cap.get(cv.CAP_PROP_POS_FRAMES)) == i + 1
                x.append(image[:, :, 1].astype(np.int16))
        assert len(x) == len(frames)
        return np.stack(x)
    finally:
        cap.release()


def orientation(ref, coded):
    """Acuerdo verde con signo píxel a píxel, donde las dos fuentes ya diferían."""
    assert ref.shape == coded.shape and ref.ndim == 2
    height, width = ref.shape
    assert height > 0 and width >= 3
    # Desplazar solo el mapa codificado, conservando el mismo denominador RGB.
    rows, cols = np.nonzero(ref)
    selected = np.sign(ref[rows, cols])
    product = selected * np.sign(coded[rows, cols])
    moved = sum(
        int(selected.astype(np.int32) @ np.sign(coded[rows, (cols + dx) % width]))
        for dx in (width // 3, -(width // 3))
    )
    n = int(np.count_nonzero(ref))
    agreed = int((product > 0).sum())
    inverted = int((product < 0).sum())
    return {
        "reference": n,
        "same": agreed,
        "opposite": inverted,
        "outside": int(np.count_nonzero((ref == 0) & (coded != 0))),
        "net": (agreed - inverted) / n if n else None,
        "shiftedSum": moved,
        "local": (2 * (agreed - inverted) - moved) / (2 * n) if n else None,
    }


def offsets(active):
    return OFFSETS if 7.5 <= active["T"] <= 8.5 else OFFSETS[:2]


def samples(active):
    return tuple(range(1 - WINDOW, offsets(active)[-1] + 1))


def compare(rows):
    import cv2 as cv

    cv.setNumThreads(1)
    active = rows[0]
    t = round(active["T"] * 30)
    frames = [round(active["start"] * 30) + t + j for j in samples(active)]
    pairs = {}
    for c in CRFS:
        x, y = [r for r in rows if r["crf"] == c and r["case"] != "nula"]
        assert (x["case"], y["case"]) == ("llega", "detenida")
        assert x["seed"] == y["seed"] == active["seed"]
        assert x["target"] == y["target"] == active["target"]
        assert x["start"] == y["start"] == active["start"]
        assert x["T"] == active["T"] and x["frames"] == y["frames"] > frames[-1]
        pairs[c] = read_green(x, frames) - read_green(y, frames)
    return measure(active, pairs)


def measure(active, pairs):
    assert all(len(pairs[c]) == len(samples(active)) for c in CRFS)
    points = {
        str(c): [orientation(ref, x) for ref, x in zip(pairs[0], pairs[c], strict=True)]
        for c in (18, 28)
    }
    return {
        "seed": active["seed"],
        "T": active["T"],
        "crf": {
            k: [v[TRACE.index(offset)] for offset in offsets(active)]
            for k, v in points.items()
        },
        "trace": {
            k: [
                [
                    r[y]
                    for y in ("reference", "same", "opposite", "outside", "shiftedSum")
                ]
                for r in series
            ]
            for k, series in points.items()
        },
    }


def persistent(series):
    """Cuadros con acuerdo positivo y superior al de las dos posiciones desplazadas."""
    return [
        n > 0 and same > opposite and 2 * (same - opposite) > shifted
        for n, same, opposite, _, shifted in series
    ]


def persistence(series, offset):
    end = TRACE.index(offset) + 1
    flags = persistent(series[:end])
    hits = [all(flags[j : j + WINDOW]) for j in range(len(flags) - WINDOW + 1)]
    return hits[-1], any(hits)


def summarize(rows, frames=OFFSETS):
    out = {}
    for c in ("18", "28"):
        out[c] = []
        for j in range(len(frames)):
            points = [r["crf"][c][j] for r in rows]
            net = [p["net"] for p in points if p["net"] is not None]
            local = [p["local"] for p in points if p["local"] is not None]
            windows = [persistence(r["trace"][c], frames[j]) for r in rows]
            out[c].append(
                {
                    "observed": len(net),
                    "medianNet": median(net) if net else None,
                    "positive": sum(x > 0 for x in net),
                    "inverted": sum(x < 0 for x in net),
                    "undifferentiated": sum(
                        p["same"] == p["opposite"] == 0 and p["reference"] > 0
                        for p in points
                    ),
                    "medianN": median(p["reference"] for p in points),
                    "medianLocal": median(local) if local else None,
                    "now": sum(a for a, b in windows),
                    "ever": sum(b for a, b in windows),
                }
            )
    return out


def audit(tags):
    if not __debug__:
        raise RuntimeError("La auditoría requiere aserciones")
    raw = [(ROOT / f"meta/{s}.json").read_bytes() for tag in tags for s in GROUPS[tag]]
    hands = list(map(json.loads, raw))
    rows = []
    with ProcessPoolExecutor(2) as pool:
        for item in pool.map(compare, hands):
            rows.append(item)
            if len(rows) % 6 == 0:
                print(len(rows), flush=True)
    return report(rows, sha256(b"".join(raw)).hexdigest())


def report(complete, proof):
    rows = [r for r in complete if 7.5 <= r["T"] <= 8.5]
    early = [r for r in complete if r["T"] < 7.5]
    late = [r for r in complete if r["T"] > 8.5]
    assert (
        len(complete)
        == len({r["seed"] for r in complete})
        == len(rows) + len(early) + len(late)
    )
    out = {
        "proof": proof,
        "offsetFrames": OFFSETS,
        "traceFrames": TRACE,
        "traceColumns": ["reference", "same", "opposite", "outside", "shiftedSum"],
        "window": WINDOW,
        "summaries": {
            "band": summarize(rows),
            "lower": summarize([r for r in rows if r["T"] < 8]),
            "upper": summarize([r for r in rows if r["T"] >= 8]),
        },
        "pairs": rows,
        "short": {
            "offsetFrames": OFFSETS[:2],
            "traceFrames": TRACE[:20],
            "pairs": early + late,
            "early": summarize(early, OFFSETS[:2]),
            "late": summarize(late, OFFSETS[:2]),
            "byTag": {
                tag: summarize([r for r in complete if r["seed"] in group], OFFSETS[:2])
                for tag, group in GROUPS.items()
                if any(r["seed"] in group for r in complete)
            },
        },
    }
    return out


def main():
    out = audit(TAGS)
    out["extra"] = audit(("extra",))
    (HERE / "HuellaBanco496.json").write_text(
        json.dumps(out, allow_nan=False, separators=(",", ":")) + "\n"
    )
    print(out["summaries"]["band"])


if __name__ == "__main__":
    main()
