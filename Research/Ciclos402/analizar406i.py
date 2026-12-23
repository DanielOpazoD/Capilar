"""Resumir los estímulos sintéticos nuevos de 406i. Solo se publican cantidades técnicas."""

import json
from itertools import product

import numpy as np

from comparar406i import BANDS, HERE, compare

ROOT = HERE.parents[1] / "build/ciclos402/camara406i"
TIMES = (7.0, 7.9, 8.0, 8.5)
DIMENSIONS = ("t90", "amplitude", "double", "mbps")


def measure(row):
    ta, tb = (np.asarray(row[name]) for name in ("pts", "decoded"))
    if not (
        ta.shape == tb.shape == (360,)
        and np.all(np.abs(ta - np.arange(360) / 30) < 1.0e-6)
        and np.all(np.diff(tb) > 0)
        and np.all(np.abs(tb - ta) <= 0.004)
    ):
        raise ValueError("Reloj inesperado")
    for name in ("sourceRG", "movieRG"):
        arr = np.asarray(row[name])
        if arr.shape != (360, 13) or not np.all(np.abs(arr) <= 255):
            raise ValueError("Tamaño o rango incorrecto de la referencia de color")
    a = compare(row["summary"], 2.0)
    if a["interruptions"] or a["pairedFrames"] != 360:
        raise ValueError("Discontinuidad")
    if any(b["cells"] != 39 or not b["complete"] for b in a["bands"].values()):
        raise ValueError("Perfil incompleto en el fantoma")
    return {
        **row["scene"],
        "offsetMS": float(np.max(np.abs(tb - ta)) * 1e3),
        "movieBytes": row["bytes"],
        "bands": a["bands"],
    }


def collect(folder):
    rows = []
    for t, amp, double, ceiling in product(
        TIMES, [6.0, 18.0], [False, True], [1.0, 0.899]
    ):
        anchor = None
        for mbps in (12, 2):
            file = folder / f"{t}-{ceiling}-{amp}-{str(double).lower()}-{mbps}.json"
            obj = json.loads(file.read_text())
            scene = {
                "t90": t,
                "amplitude": amp,
                "double": double,
                "ceiling": ceiling,
                "mbps": mbps,
            }
            if obj["scene"] != scene:
                raise ValueError("Estímulo inesperado")
            before = (
                obj["sourceRG"],
                [
                    (b["block"], b["zone"], b["count"], b["cameraDelta"])
                    for b in obj["summary"]["bins"]
                ],
            )
            if anchor is not None and before != anchor:
                raise ValueError("Los dos MOV no partieron del mismo perfil")
            anchor = before
            rows.append(measure(obj))
    return rows


def summarize(rows):
    result = {
        "frames": 360 * len(rows),
        "captures": len(rows),
        "maxOffsetMS": max(r["offsetMS"] for r in rows),
    }
    for lo, _ in BANDS:
        blocks = [r["bands"][str(lo)] for r in rows]
        result[str(lo)] = {
            "absoluteDifference": float(
                np.mean([b["meanAbsoluteDifference"] for b in blocks])
            ),
            **{
                k: sum(b[k] for b in blocks)
                for k in ("used", "informative", "reversed", "nearZero")
            },
        }
    pairs = {}
    for r in rows:
        key = tuple(r[k] for k in DIMENSIONS)
        pair = pairs.setdefault(key, {})
        if r["ceiling"] in pair:
            raise ValueError("Condición duplicada")
        pair[r["ceiling"]] = r["bands"]["8.5"]
    result["pairs"] = len(pairs)
    for channel in ("direct", "movie"):
        key = channel + "Median"
        success = np.array([pair[1.0][key] for pair in pairs.values()])
        stop = np.array([pair[0.899][key] for pair in pairs.values()])
        diff = success - stop
        result[channel] = {
            "positiveOnContinuing": int((success >= (0.01 - 1e-12)).sum()),
            "positiveOnStopped": int((stop >= (0.01 - 1e-12)).sum()),
            "onlyContinuing": int(
                ((success >= (0.01 - 1e-12)) & (stop < (0.01 - 1e-12))).sum()
            ),
            "medianContinuing": float(np.median(success)),
            "medianStopped": float(np.median(stop)),
            "ordered": int((diff > 1.0e-9).sum()),
            "inverted": int((diff < -1.0e-9).sum()),
            "tied": int((np.abs(diff) <= 1.0e-9).sum()),
        }
    return result


def report(rows):
    return {
        "schema": "fantoma-406i",
        "all": summarize(rows),
        "subsets": {
            k: {
                str(value): summarize([r for r in rows if r[k] == value])
                for value in sorted({r[k] for r in rows})
            }
            for k in DIMENSIONS
        },
        "rows": rows,
    }


def main():
    data = report(collect(ROOT))
    (HERE / "Fantoma406i.json").write_text(
        json.dumps(data, allow_nan=False, indent=2) + "\n"
    )
    print(data["all"])


if __name__ == "__main__":
    main()
