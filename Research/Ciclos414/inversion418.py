"""Análisis pareado posterior al examen. No altera ni reentrena el lector."""

import json
from collections import Counter

import numpy as np

from banco418 import GROUPS, profiles
from banco418 import read as videos
from metricas418 import HERE, read


def inspect():
    from luz378 import extract

    data = {}
    for tag in GROUPS:
        z = profiles(tag)
        for i, (r, c) in enumerate(zip(videos(tag), extract(z), strict=True)):
            if not z["valid"][i]:
                continue
            # Positivo implica déficit de color más alto que el del otro miembro.
            data[r["key"]] = {
                "raw": 0.74 * z["g"][i] + 0.26 * z["b"][i],
                "normalized": c[:, :13],
            }
    table = {r["key"]: r for r in read()}
    pairs = json.loads((HERE / "Pixeles418b.json").read_text())["pairs"]
    counts = Counter()
    rows = []
    for pair in pairs:
        i, j = pair["key"], pair["control"]
        if not (i in data and j in data):
            continue
        a, b = table[i], table[j]
        assert (
            abs(float(a["origin"]) - float(b["origin"])) < 1e-4 or a["sha"] != b["sha"]
        )

        def measures(k, i=i, j=j):
            # Último segundo observado, en cada uno de los 13 puntos de la misma escena.
            d = data[j][k][-4:].mean(0) - data[i][k][-4:].mean(0)
            return {
                "median": float(np.median(d)),
                "towardRecovery": int(sum(d > 1e-5)),
                "opposite": int(sum(d < -1e-5)),
            }

        def diff(k, a=a, b=b):
            return float(b[k]) - float(a[k])

        w = {
            "key": i,
            "control": j,
            "crf": a["crf"],
            "seed": a["seed"],
            "sameUntilT": pair["sameThroughT90"],
            "startDelta": diff("origin"),
            "raw": measures("raw"),
            "normalized": measures("normalized"),
            "gapDelta": diff("conjunto_gapEnd"),
            "eventDelta": -diff("conjunto_event"),
            "fp": bool(b["stats"]["final"].get("fp")),
            "newFP": bool(
                b["stats"]["final"].get("fp") and not b["stats"]["prev412"].get("fp")
            ),
        }
        rows.append(w)
        for label in ("all", w["crf"], "fp" if w["fp"] else "other"):
            counts[label, "pairs"] += 1
            counts[label, "differentOrigin"] += int(abs(w["startDelta"]) > 1e-4)
            for k in ("raw", "normalized", "gapDelta", "eventDelta"):
                d = w[k]["median"] if k in ("raw", "normalized") else w[k]
                counts[label, k + "_reversed"] += int(d < -1e-5)
                counts[label, k + "_tie"] += int(abs(d) <= 1e-5)
    result = {
        k: {j: v for (g, j), v in counts.items() if g == k}
        for k in sorted({k for k, _ in counts})
    }
    print(result["all"], result.get("fp"))
    for w in rows:
        if w["newFP"]:
            print(w)
    (HERE / "Inversion418.json").write_text(
        json.dumps({"groups": result, "pairs": rows}, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    inspect()
