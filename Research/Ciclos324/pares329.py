"""¿Cuándo se distingue la recuperación de la detención en los videos nativos?"""

import csv
import json
import math
import sys
from pathlib import Path

from informe329 import datasets

ROOT = Path(__file__).resolve().parent
CSV = ROOT / "Pares329.csv"


def export():
    import numpy as np

    from entradas329 import BUILD, FRESH

    table = []
    for bank in FRESH:
        path = BUILD / "lectura" / bank / "entradas/Aestres.npz"
        rows = json.loads(path.with_suffix(".json").read_text())
        with np.load(path, allow_pickle=False) as a:
            x = a["profile"]
        for j in range(0, len(rows), 2):
            a, b = rows[j : j + 2]
            assert (
                a["T"]
                and b["T"] is None
                and a["start"] == b["start"]
                and a["seed"] == b["seed"]
            )
            i, k = a["index"], b["index"]
            stats = json.loads(
                (BUILD / bank / "audit" / (str(a["seed"]) + ".json")).read_text()
            )
            first = stats["firstDifference"]["perfusion"][j // 2 % 4]
            equal = "" if i is None or k is None else int(np.array_equal(x[i], x[k]))
            table.append(
                {
                    "serie": bank,
                    "seed": a["seed"],
                    "key": a["key"],
                    "control": b["key"],
                    "firstFrame": first,
                    "equalInput": equal,
                }
            )
    with CSV.open("w", newline="") as f:
        w = csv.DictWriter(f, list(table[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(table)


def main():
    by, _ = datasets()
    results = {}
    with CSV.open() as f:
        pairs = list(csv.DictReader(f))
    for bank in ("examen", "frontera"):
        rows = {r["key"]: r for r in by[bank]}
        lag = []
        ambiguous = []
        for p in pairs:
            if p["serie"] != bank:
                continue
            a, b = rows[p["key"]], rows[p["control"]]
            assert a["seed"] == p["seed"] == b["seed"] and a["arm"] == b["arm"]
            frame = int(p["firstFrame"]) - round(a["start"] * 30)
            lag.append(frame - math.ceil(a["T"] * 30))
            if frame > 297 or p["equalInput"] == "1":
                ambiguous.append(
                    {
                        **p,
                        "afterRelease": frame / 30,
                        "T": a["T"],
                        "ceiling": b["ceiling"],
                        "readings": [a["328"], b["328"]],
                        "route": [a["route"], b["route"]],
                    }
                )
        assert len(lag) == 384
        results[bank] = {
            "pairs": len(lag),
            "delayed": sum(d > 0 for d in lag),
            "overHalf": sum(d > 15 for d in lag),
            "maxDelayFrames": max(lag),
            "ambiguous": ambiguous,
        }
    (ROOT / "Pares329.json").write_text(
        json.dumps(results, indent=2, ensure_ascii=False) + "\n"
    )
    print(results)


if __name__ == "__main__":
    if "--exportar" in sys.argv:
        export()
    main()
