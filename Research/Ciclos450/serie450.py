"""Control local de la señal antes y después del MOV. No estima una duración clínica."""

import argparse
import json
from pathlib import Path
from collections import Counter
from statistics import mean

INVALID = {
    "weakTexture",
    "ambiguous",
    "mismatch",
    "edge",
    "unstable",
    "lost",
    "cameraClipped",
    "bothClipped",
}
ISSUES = {"unconfirmed", "exposure", "balance", "focus", "lost"}


def require(valid):
    if not valid:
        raise ValueError("Serie 450 incompleta o inconsistente")


def integer(x, lim):
    return type(x) is int and 0 <= x <= lim


def validate(doc):
    require(
        isinstance(doc, dict)
        and doc.get("schema") == "capilar-signal-450"
        and doc.get("pixelsPerZone") == 729
    )
    frames = doc["frames"]
    require(
        isinstance(frames, list)
        and 2 <= len(frames) <= 1200
        and doc["pairs"] == len(frames)
    )
    require(
        all(
            integer(doc[k], 10**7)
            for k in ("dropped", "skipped", "gaps", "maximumOffsetUS", "pairs")
        )
    )
    origins = [None] * 13
    gaps = worst = 0
    prev_c = prev_m = -1
    for i, f in enumerate(frames):
        c, m = f["cameraUS"], f["movieUS"]
        require(integer(c, 39999999) and integer(m, 40004999) and abs(c - m) <= 4000)
        worst = max(worst, abs(c - m))
        gap = False
        if i:
            require(c > prev_c and m > prev_m)
            gap = max(c - prev_c, m - prev_m) > 50000
        require(f["gap"] is gap)
        gaps += gap
        prev_c, prev_m = c, m
        require(
            isinstance(f["issues"], list)
            and set(f["issues"]) <= ISSUES
            and len(set(f["issues"])) == len(f["issues"])
        )
        require(isinstance(f["zones"], list) and len(f["zones"]) == 13)
        for j, z in enumerate(f["zones"]):
            status = z["status"]
            require(status in INVALID | {"paired", "movieClipped"})
            expected = (
                "unstable"
                if set(f["issues"]) - {"lost"}
                else "lost"
                if f["issues"]
                else None
            )
            require(
                status == expected if expected else status not in ("unstable", "lost")
            )
            for k, use in [
                ("camera", status not in INVALID),
                ("movie", status == "paired"),
            ]:
                require((k in z) == use)
                if use:
                    v = z[k]
                    require(
                        isinstance(v, list)
                        and len(v) == 3
                        and all(type(a) is int and abs(a) <= 185895 for a in v)
                    )
            if "camera" in z and origins[j] is None:
                require(z["camera"] == [0, 0, 0])
                origins[j] = c
    require(gaps == doc["gaps"] and worst == doc["maximumOffsetUS"])
    require(any(v is not None for v in origins) and origins == doc["originUSByZone"])


def changes(rows, span):
    # Solo intervalos enteros de seguimiento, sin interpolar ni comparar a través de huecos.
    out = []
    left = 0
    for i, (c, m, x, y) in enumerate(rows):
        while left < i and abs(c - rows[left + 1][0] - span) < abs(
            c - rows[left][0] - span
        ):
            left += 1
        a, b, u, v = rows[left]
        if abs(c - a - span) <= 25000 and abs(m - b - span) <= 25000:
            dx, dy = [
                ((p[0] - q[0]) - (p[1] - q[1])) / 729 for p, q in [(x, u), (y, v)]
            ]
            out.append((dx, dy))
    return out


def stats(d):
    informative = [(a, b) for a, b in d if abs(a) >= 0.5]
    return dict(
        windows=len(d),
        maeRG=mean(abs(b - a) for a, b in d) if d else None,
        informative=len(informative),
        reversals=sum(a * b < 0 for a, b in informative),
        erased=sum(abs(b) <= 0.1 * abs(a) for a, b in informative),
        gain=sum(a * b for a, b in informative) / sum(a * a for a, b in informative)
        if informative
        else None,
    )


def analyze(doc, start=None):
    validate(doc)
    frames = doc["frames"]
    if start is not None:
        require(integer(start, frames[-1]["cameraUS"]))
        frames = [f for f in frames if start <= f["cameraUS"] <= start + 10000000]
        require(len(frames) >= 2)
    zones = []
    all_windows = {250000: [], 1000000: []}
    for j in range(13):
        runs = [[]]
        counts = Counter()
        errors = []
        for f in frames:
            z = f["zones"][j]
            counts[z["status"]] += 1
            if f["gap"] or z["status"] != "paired":
                if runs[-1]:
                    runs.append([])
            if z["status"] != "paired":
                continue
            a, b = z["camera"], z["movie"]
            runs[-1].append((f["cameraUS"], f["movieUS"], a, b))
            errors.append([abs(i - k) / 729 for i, k in zip(a, b)])
        item = dict(
            zone=j + 1,
            counts=dict(counts),
            paired=counts["paired"],
            durationUS=max((r[-1][0] - r[0][0] for r in runs if r), default=0),
            maeRGB=[mean(ch) for ch in zip(*errors)] if errors else None,
        )
        for span in all_windows:
            d = [pair for r in runs for pair in changes(r, span)]
            all_windows[span].extend(d)
            item[str(span)] = stats(d)
        zones.append(item)
    return dict(
        schema="comparacion-450",
        scope="full" if start is None else "post",
        frames=len(frames),
        observedUS=frames[-1]["cameraUS"] - frames[0]["cameraUS"],
        wholeFile={
            k: doc[k]
            for k in ("pairs", "dropped", "skipped", "gaps", "maximumOffsetUS")
        },
        pairedFraction=sum(z["paired"] for z in zones) / (len(frames) * 13),
        windows={str(span): stats(d) for span, d in all_windows.items()},
        zones=zones,
    )


def read(path):
    require(0 < path.stat().st_size <= 12_000_000)
    return json.loads(path.read_text(encoding="utf-8-sig"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archivo", type=Path)
    parser.add_argument(
        "--retirada-us",
        type=int,
        help="Marca observada desde el principio del archivo, en microsegundos. Analiza hasta diez segundos después.",
    )
    args = parser.parse_args()
    try:
        result = analyze(read(args.archivo), args.retirada_us)
    except (ValueError, KeyError, TypeError, OSError, RecursionError):
        parser.error("No se pudo verificar el archivo de señal 450.")
    print(json.dumps(result, allow_nan=False, indent=2))
