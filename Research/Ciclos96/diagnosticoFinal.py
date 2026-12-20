"""Resumen emparejado de los dos exámenes ya abiertos, sin efecto en la política."""

from collections import Counter
from campo96 import read, write, ROOT
import sys

sys.path.insert(0, str(ROOT / "auditoria"))
from medir import score

folder = ROOT / "r101"


def summarize(rr):
    stat = Counter()
    added = []
    gains = []
    switched = []
    for r in rr:
        b, e = [score(r, r[m]) for m in ("base", "event")]
        stat["hands"] += 0
        if e["fp"] or b["fp"]:
            switched.append(
                dict(
                    key=r["key"],
                    slot=r["slot"],
                    seed=r["seed"],
                    base=b["fp"],
                    event=e["fp"],
                )
            )
        if e["valid"] and not b["valid"]:
            added.append(
                dict(
                    key=r["key"],
                    seed=r["seed"],
                    slot=r["slot"],
                    t=r["T"],
                    error=e["error"],
                    hit=e["hit"],
                )
            )
        if e["hit"] and not b["hit"]:
            gains.append(r["seed"])
        if e["fp"] and not b["fp"]:
            stat["newFP"] += 1
    stat["hands"] = len(set(r["seed"] for r in rr))
    stat["addedHands"] = len(set(r["seed"] for r in added))
    stat["gainHands"] = len(set(gains))
    return dict(stats=dict(stat), additions=added, falseCases=switched)


summary = {}
for k, n in [("main", "Lecturas"), ("stress", "LecturasReto")]:
    summary[k] = summarize(read(folder / (n + ".json")))
    print(k, summary[k]["stats"])
full = read(folder / "Pares.json")
stress = read(folder / "Reto.json")["globalStats"]
summary["confirmed"] = bool(
    full["pass"]
    and full["global"]["all"]["event"]["valid"] > full["global"]["all"]["base"]["valid"]
    and not stress["new"]
    and not stress["newOrigin"]
)
write(folder / "Dictamen.json", summary)
