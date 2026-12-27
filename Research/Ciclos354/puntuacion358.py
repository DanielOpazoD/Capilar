"""Reproducir los resultados desde las tablas sin modelos ni imágenes."""

import csv
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
MODES = ("base", "mezcla", "selector", "principal", "filtro", "amplia")
BANDS = ("1,35–3", "3–6", "6–7,5", "7,5–8", "8–9,65")


def read(name):
    with (ROOT / name).open() as f:
        return list(csv.DictReader(f))


def average(a):
    a = list(a)
    return float(np.mean(a)) if a else None


def score(r, m):
    t = r[m + "_t"]
    if t == "":
        return {}
    if not r["T"]:
        return {"false": 1, "controlFP": 1}
    truth = float(r["T"])
    if float(r[m + "_at"]) + 1e-7 < float(r["start"]) + truth:
        return {"false": 1, "early": 1}
    side = int(r[m + "_side"])
    error = float(t) - truth
    same = side == (1 if truth >= 8 else -1)
    return {
        "valid": 1,
        "error": abs(error),
        "bias": error,
        "hit": int(abs(error) < 0.5),
        "joint": int(same and abs(error) < 0.5),
        "large": int(abs(error) >= 1),
        "under": int(side == -1 and truth >= 8),
        "over": int(side == 1 and truth < 8),
        "ambiguous": int(side == 0),
    }


def summary(rr, m):
    a = Counter()
    paired = []
    for r in rr:
        v = r["stats"][m]
        u = r["stats"]["base"]
        a.update(v)
        for f in ("false", "joint", "large", "under", "over"):
            a["added_" + f] += int(bool(v.get(f)) and not u.get(f))
            a["lost_" + f] += int(bool(u.get(f)) and not v.get(f))
        if v.get("valid") and u.get("valid"):
            paired.append([u["error"], v["error"]])
    counts = {
        k: a[k]
        for k in (
            "valid",
            "hit",
            "joint",
            "controlFP",
            "early",
            "false",
            "large",
            "under",
            "over",
            "ambiguous",
            "added_false",
            "lost_false",
            "added_joint",
            "lost_joint",
            "added_large",
            "lost_large",
            "added_under",
            "added_over",
            "lost_under",
            "lost_over",
        )
    }
    n = sum(bool(r["T"]) for r in rr)
    counts.update(
        n=n,
        controls=len(rr) - n,
        mae=a["error"] / a["valid"] if a["valid"] else None,
        bias=a["bias"] / a["valid"] if a["valid"] else None,
        common=len(paired),
        commonMAE=np.mean(paired, axis=0).tolist() if paired else [],
        alarmHands=len({r["seed"] for r in rr if r["stats"][m].get("false")}),
    )
    return counts


def metrics(rows, methods=MODES):
    return {m: summary(rows, m) for m in methods}
