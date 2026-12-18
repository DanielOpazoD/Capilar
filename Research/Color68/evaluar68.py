"""Comparaciones por mano. Una retirada anterior nunca puede convertirse en un acierto posterior por edición."""

import csv
import sys
from collections import defaultdict

import numpy as np
from evaluar61 import score
from evaluar67 import bootstrap, metrics
from relevo67 import read

from banco68 import OUT, ROOT, save
from decisiones68 import POLICY, apply, manifest
from evidencia68 import extract

AUDIT = ("reloj", "factores")
KEYS = ("base", "simple", "color")


def summarize(rows):
    def report(seq):
        return {k: metrics(seq, k) for k in KEYS}

    slow = [r for r in rows if r["case"] == "lento"]
    added = [r for r in rows if r["new"]]

    def ci(seq):
        return bootstrap([{**r, "zonas": r["color"]} for r in seq])

    counts = defaultdict(list)
    for v in rows:
        counts[v["seed"]].append(v)
    result = dict(
        total=report(rows),
        slow=report(slow),
        added=metrics(added, "color"),
        hands=len(counts),
        newFP=[r["key"] for r in rows if r["newFP"]],
        previous=sum(r["base"]["seconds"] is not None for r in rows),
        uncertainty=ci(rows),
        slowUncertainty=ci(slow),
    )
    for key in ["case", "condition", "law", "glove", "fingers", "bits"]:
        result[key] = {
            str(k): report([r for r in rows if r[key] == k]) for k in sorted({r[key] for r in rows})
        }
    result["slowByCondition"] = {
        str(k): report([r for r in slow if r["condition"] == k])
        for k in sorted({v["condition"] for v in slow})
    }
    result["bands"] = {str(n): report([r for r in slow if n <= r["T"] < n + 1]) for n in (6, 7, 8, 9)}
    assert len(result["newFP"]) == result["uncertainty"]["newErrors"]
    combined = result["total"]["color"]
    result["better"] = bool(
        not result["newFP"]
        and result["slow"]["color"]["valid"] > result["slow"]["base"]["valid"]
        and result["slow"]["color"]["hit"] > result["slow"]["base"]["hit"]
        and (combined["mae"] or 99.0) <= (result["total"]["base"]["mae"] or 99.0)
    )
    return result


def audit(name, rows):
    hands = defaultdict(list)
    for r in rows:
        hands[r["seed"]].append(r)
    out = dict(n=len(hands))
    if name == "reloj":
        both = []
        for v in hands.values():
            a, b = v[0], v[2]
            assert np.isclose(0.8 * a["T"], b["T"])
            if a["color"]["valid"] and b["color"]["valid"]:
                both.append(
                    dict(
                        seed=a["seed"],
                        ratio=(a["color"]["seconds"] - b["color"]["seconds"]) / (a["T"] - b["T"]),
                        success=a["color"]["hit"]
                        and b["color"]["hit"]
                        and not any(z["color"]["fp"] for z in v),
                    )
                )
        out.update(double=both, success=sum(y["success"] for y in both))
    else:
        spans = []
        for v in hands.values():
            vv = [r["color"]["seconds"] for r in v if r["color"]["valid"]]
            if len(vv) >= 2:
                spans.append(float(np.ptp(vv)))
        out.update(
            paired=len(spans), maxSpan=max(spans, default=None), over025=sum(d > 0.25 for d in spans)
        )
    return out


def compare(name):
    cfg = read(POLICY)
    assert manifest() == cfg["sources"]
    if name == "reloj":
        save(
            ROOT / "reloj-previo.json",
            [dict(key=r["key"], event=None) for r in read(ROOT / "reloj.json")],
        )
    meta = read(ROOT / f"{name}.json")
    prev = read(ROOT / f"{name}-previo.json")
    trials = extract(name)
    rows = []
    for r, b, y in zip(meta, prev, trials, strict=True):
        assert r["key"] == b["key"] == y["key"]
        event = b["event"]
        votes = y["votes"]
        a = votes[0]
        simple = event
        if a and not simple and a["p"] > 0.50 and 0.5 < a["t"] < 10:
            simple = dict(onset=a["start"], t90=a["t"], at=a["at"])
        decision = apply(event, votes, cfg["rule"])
        if event is not None:
            assert decision is event
        work = {
            k: r[k]
            for k in (
                "seed",
                "key",
                "sha",
                "T",
                "start",
                "fps",
                "glove",
                "fingers",
                "condition",
                "case",
                "law",
            )
        }
        work.update(
            group=name,
            bits=r.get("bits", -1),
            base=score(r, event),
            simple=score(r, simple),
            color=score(r, decision),
            new=decision is not None and not event,
            at=decision["at"] if decision else None,
            onset=decision["onset"] if decision else None,
            previousOnset=event["onset"] if event else None,
            previousAt=event["at"] if event else None,
        )
        work["newFP"] = work["new"] and work["color"]["fp"]
        if work["new"]:
            assert 0 < decision["t90"] < 10 and decision["at"] - decision["onset"] <= 10.0
        rows.append(work)
    result = summarize(rows)
    if name in AUDIT:
        result["audit"] = audit(name, rows)
    save(ROOT / f"{name}-lecturas.json", rows)
    save(ROOT / f"{name}-rendimiento.json", result)
    export(OUT / f"{name}.csv", rows)
    print(name, result["added"], len(result["newFP"]), flush=True)
    return result


def export(dst, rows):
    def flat(r):
        v = {k: t for k, t in r.items() if not isinstance(t, dict)}
        for method in KEYS:
            v.update({f"{method}_{k}": x for k, x in r[method].items()})
        return v

    OUT.mkdir(exist_ok=True, parents=True)
    with dst.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, list(flat(rows[0])))
        w.writeheader()
        w.writerows(map(flat, rows))


if __name__ == "__main__":
    for k in sys.argv[1:]:
        compare(k)
