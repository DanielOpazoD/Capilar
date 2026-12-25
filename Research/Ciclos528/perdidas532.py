"""Análisis posterior, sin intervenir en las decisiones selladas."""

import json
from rutas532 import HERE

data = json.loads((HERE / "Evaluacion532.json").read_text())


def steps(r):
    d = r["features"]
    if not d:
        return 0
    if d["track"] < 0.45 or d["strength"] < 5 or d["drift"] >= 0.11:
        return 1
    if d["drop"] < 0.045 or d["agree"] < 0.77:
        return 2
    if d["refjump"] >= 0.021 or d["flicker"] >= 0.08:
        return 3
    if not r["signal"]:
        return 4
    if not r["curve"]:
        return 5
    if (
        d["diff"] > 0.2
        or d["stable"] >= 0.13
        or d["sd"] >= 0.12
        or d["truthfree"] >= 0.58
    ):
        return 6
    if (
        d["sat"] >= 0.08
        or d["time"] > d["left"] - 0.15
        or d["hit"] <= 0.31
        or d["level"] <= 0.89
        or d["track"] < 0.65
    ):
        return 7
    return 8


def tab(rows):
    v = [steps(r) for r in rows]
    return dict(
        n=len(rows),
        windows=sum(i >= 1 for i in v),
        track=sum(i >= 2 for i in v),
        change=sum(i >= 3 for i in v),
        light=sum(i >= 4 for i in v),
        signal=sum(i >= 5 for i in v),
        curve=sum(i >= 6 for i in v),
        stable=sum(i >= 7 for i in v),
        common=sum(i >= 8 for i in v),
        primary=sum(bool(r["primary"]) for r in rows),
        backup=sum(bool(r["backup"]) for r in rows),
    )


groups = {
    "visible": [r for r in data if r["T"] and r["T"] <= r["available"]],
    "truncated": [r for r in data if r["T"] and r["T"] > r["available"]],
    "null": [r for r in data if r["case"] == "nula"],
}
for k in [0.89, 0.895]:
    groups[str(k)] = [r for r in data if r["limit"] == k]
for k in [0, 18, 28]:
    groups["visible" + str(k)] = [r for r in groups["visible"] if r["crf"] == k]
result = {k: tab(rows) for k, rows in groups.items()}
print(result["visible"])
(HERE / "Perdidas532.json").write_text(json.dumps(result, indent=2) + "\n")
