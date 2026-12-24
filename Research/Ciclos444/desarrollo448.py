"""Comparación de decisiones en material de desarrollo identificado."""

import json
from datos448 import WORK, HERE
from politica448 import reader
import numpy as np


def stats(rows, policy):
    missed = fp = newfp = hits = good = n = added = opened = under = wrong = 0
    errors = []
    for r in rows:
        prev = r["final"]
        c = policy(r)
        t = r["T"]
        if not c:
            continue
        if not t or c["at"] + 1e-7 < r["start"] + t:
            fp += 1
            newfp += int(not prev)
            continue
        ok = (t >= 8) == (c["side"] == 1)
        wrong += int(not ok)
        under += int(not ok and not prev)
        if not c["t"]:
            continue
        if t >= 8:
            continue
        n += 1
        added += int(not prev)
        error = abs(c["t"] - t)
        errors.append(error)
        hits += int(error < 0.5)
        opened += int(error < 0.5 and not prev)
    return dict(
        n=n,
        hit=hits,
        mae=np.mean(errors) if errors else None,
        fp=fp,
        newFP=newfp,
        wrong=wrong,
        newWrong=under,
        new=added,
        newHits=opened,
    )


def run():
    result = {}
    for group in ("442", "436R", "444"):
        paths = (
            sorted(WORK.glob(group + "*_score.json"))
            if group != "444"
            else [WORK / "444desarrollo_score.json"]
        )
        rows = [r for path in paths for r in json.loads(path.read_text())]
        if not rows:
            continue
        report = {"count": len(rows), "442": stats(rows, lambda r: r["final"])}
        for w in (0, 0.25, 0.5, 0.75, 1):
            report[f"weight_{w}"] = stats(rows, lambda r: reader(r, 1.1, w, 0)[0])
        for threshold in (0.75, 0.8, 0.825, 0.85, 0.875, 0.9):
            report[f"gate_{threshold}"] = stats(
                rows, lambda r: reader(r, threshold, 0.5, 0.5)[0]
            )
        result[group] = report
        print(group, len(rows))
        for k, x in list(report.items())[1:]:
            print(k, " ".join(str(round(float(i), 3)) for i in x.values()))
    (HERE / "Desarrollo448.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    run()
