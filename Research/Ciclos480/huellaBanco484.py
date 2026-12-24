"""Diagnóstico de orientación y localización de diferencias entre dos desenlaces RGB.

Esta prueba usa la pareja y el instante verdaderos. Está fuera del lector.
"""

import json
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from statistics import median

import numpy as np

from banco484 import CRFS, GROUPS, ROOT
from colisiones484 import HERE, TAGS

OFFSETS = (0, 15, 30)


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
    assert ref.shape == coded.shape
    product = np.sign(ref) * np.sign(coded)
    n = int(np.count_nonzero(ref))
    agreed = int((product > 0).sum())
    inverted = int((product < 0).sum())
    return {
        "reference": n,
        "same": agreed,
        "opposite": inverted,
        "outside": int(np.count_nonzero((ref == 0) & (coded != 0))),
        "net": (agreed - inverted) / n if n else None,
    }


def compare(rows):
    import cv2 as cv

    cv.setNumThreads(1)
    active = rows[0]
    t = round(active["T"] * 30)
    frames = [round(active["start"] * 30) + t + j for j in OFFSETS]
    pairs = {}
    for c in CRFS:
        x, y = [r for r in rows if r["crf"] == c and r["case"] != "nula"]
        assert (x["case"], y["case"]) == ("llega", "detenida")
        assert x["seed"] == y["seed"] == active["seed"]
        assert x["target"] == y["target"] == active["target"]
        assert x["start"] == y["start"] == active["start"]
        assert x["T"] == active["T"] and x["frames"] == y["frames"] > frames[-1]
        pairs[c] = read_green(x, frames) - read_green(y, frames)
    return {
        "seed": active["seed"],
        "T": active["T"],
        "crf": {
            str(c): [
                orientation(ref, x) for ref, x in zip(pairs[0], pairs[c], strict=True)
            ]
            for c in (18, 28)
        },
    }


def summarize(rows):
    out = {}
    for c in ("18", "28"):
        out[c] = []
        for j in range(len(OFFSETS)):
            points = [r["crf"][c][j] for r in rows]
            net = [p["net"] for p in points if p["net"] is not None]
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
                }
            )
    return out


def main():
    if not __debug__:
        raise RuntimeError("La auditoría requiere aserciones")
    raw = [(ROOT / f"meta/{s}.json").read_bytes() for tag in TAGS for s in GROUPS[tag]]
    hands = [r for r in map(json.loads, raw) if 7.5 <= r[0]["T"] <= 8.5]
    assert len(hands) == 48
    rows = []
    with ProcessPoolExecutor(2) as pool:
        for item in pool.map(compare, hands):
            rows.append(item)
            if len(rows) % 6 == 0:
                print(len(rows), flush=True)
    out = {
        "proof": sha256(b"".join(raw)).hexdigest(),
        "offsetFrames": OFFSETS,
        "summaries": {
            "band": summarize(rows),
            "lower": summarize([r for r in rows if r["T"] < 8]),
            "upper": summarize([r for r in rows if r["T"] >= 8]),
        },
        "pairs": rows,
    }
    (HERE / "HuellaBanco484.json").write_text(
        json.dumps(out, allow_nan=False, separators=(",", ":")) + "\n"
    )
    print(out["summaries"]["band"])


if __name__ == "__main__":
    main()
