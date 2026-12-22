"""Desglose posterior por etapa y mano. Solo se recalculan las decisiones congeladas."""

import csv
import json
from collections import Counter

import numpy as np

from informe323 import CSV, FRESH, ROOT, compare, parse, report


def steps(rows):
    # Se separan entradas, salidas y cambios entre dos lecturas de la misma recuperación.
    z = {}
    for name, group in (
        ("retiradas", [r for r in rows if r["244"] and not r["322"]]),
        ("comunes", [r for r in rows if r["244"] and r["322"]]),
        ("adicionales", [r for r in rows if not r["244"] and r["322"]]),
    ):
        z[name] = {m: report(group, m) for m in ("244", "322")}
        z[name]["delta"] = z[name]["322"]["hit"] - z[name]["244"]["hit"]
    base = report(rows, "244")
    candidate = report(rows, "322")
    assert candidate["hit"] - base["hit"] == sum(v["delta"] for v in z.values())
    miss = [r for r in rows if r["T"] is not None and not r["244"]]
    possible = [r for r in miss if r["310"] or r["316"]]
    eligible = [
        r for r in possible if any(compare(r, m)[0] < 0.5 for m in ("310", "316"))
    ]
    z["opportunities"] = {
        "unmeasured": len(miss),
        "proposals": len(possible),
        "absent": len(miss) - len(possible),
        "oneEarlierClockCorrect": len(eligible),
        "routes": dict(Counter(r["route"] for r in possible)),
        "whenEarlierCorrect": dict(Counter(r["route"] for r in eligible)),
    }
    return z


def categories(rows, m):
    counts = Counter()
    for r in rows:
        actual = "control" if r["T"] is None else "slow" if r["T"] >= 8 else "before"
        category = (
            "abstain" if r[m] is None else "slow" if r[m]["t90"] >= 8 else "before"
        )
        counts[actual, category] += 1
    return {
        a: {b: counts[a, b] for b in ("abstain", "before", "slow")}
        for a in ("control", "before", "slow")
    }


def by_hand(rows):
    vals = []
    for s in sorted({r["seed"] for r in rows}):
        same = [r for r in rows if r["seed"] == s]
        vals.append([report(same, m)["hit"] for m in ("244", "322")])
    d = np.diff(vals, axis=1)
    return {
        "hands": len(vals),
        "improved": int((d > 0).sum()),
        "declined": int((d < 0).sum()),
        "unchanged": int((d == 0).sum()),
    }


def internal(rows, profiles, paired):
    # Diagnóstico de las recuperaciones que ninguno de los tres lectores previos propuso.
    def no_prior(r):
        return not any(r[m] for m in ("244", "310", "316"))

    pos = [r for r in rows if r["T"] is not None and no_prior(r)]
    neg = [r for r in rows if r["T"] is None and no_prior(r)]
    out = {}
    for m in ("316", "322"):
        active = [r for r in pos if r["key"] in profiles]
        controls = [r for r in neg if r["key"] in profiles]

        def p(r, model=m):
            return float(profiles[r["key"]]["p" + model])

        def hit(r, model=m):
            return abs(float(profiles[r["key"]]["t" + model]) - r["T"]) < 0.5

        confident = [r for r in active if p(r) > 0.95]
        usable = [r for r in active if paired[r["key"]] in profiles]
        out[m] = {
            "remaining": len(pos),
            "available": len(active),
            "correct": sum(hit(r) for r in active),
            "controls": len(controls),
            "highNeg": sum(p(r) > 0.95 for r in controls),
            "high": len(confident),
            "highCorrect": sum(hit(r) for r in confident),
            "paired": len(usable),
            "wellRanked": sum(
                p(r) > float(profiles[paired[r["key"]]]["p" + m]) + 1e-5 for r in usable
            ),
        }
    return out


def audit():
    with CSV.open() as f:
        fresh = [parse(r) for r in csv.DictReader(f) if r["serie"] in FRESH]
    assert len(fresh) == 2304
    primary = [r for r in fresh if r["serie"] != FRESH[-1]]
    border = [r for r in fresh if r["serie"] == FRESH[-1]]
    out = {}
    with (ROOT / "Perfiles323.csv").open() as f:
        profiles = {r["key"]: r for r in csv.DictReader(f)}
    with (ROOT / "Identidad323.csv").open() as f:
        paired = {r["event"]: r["control"] for r in csv.DictReader(f)}
    for key, rows in [("principal", primary), ("frontera", border)]:
        out[key] = {
            "stages": steps(rows),
            "byHand": by_hand(rows),
            "categories": {m: categories(rows, m) for m in ("244", "316", "322")},
        }
        out[key]["internal"] = internal(rows, profiles, paired)
        print(out[key]["internal"])
        print(
            key,
            out[key]["stages"]["opportunities"],
            out[key]["byHand"],
            out[key]["categories"]["322"],
        )
    (ROOT / "Balance323.json").write_text(
        json.dumps(out, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    audit()
