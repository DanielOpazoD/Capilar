"""Diagnóstico exploratorio tras cerrar la evaluación, sin ajustar el lector."""

import csv
import json
from collections import Counter

from evaluar340 import ROOT, classify, read, score


def main():
    trial = {r["key"]: r for r in read("Ablacion340.csv")}
    primary = read("Tomas340.csv")
    active = {r["key"]: r for r in primary}
    twin = {r["control"]: r for r in read("Gemelos338.csv")}
    full = {r["key"]: r for r in read("Optica338.csv")}
    index = {
        (r["family"], r["seed"], bool(r["T"])): r
        for r in primary
        if r["camera"] == "movimiento"
    }
    selected = [
        r
        for r in primary
        if r["family"] != "nula"
        and r["camera"] == "perfil"
        and float(r["contrast"]) == 1
    ]
    assert (
        set(trial) == {r["key"] for r in selected if r["family"] == "hill"}
        and len(trial) == 100
    )
    out = []
    stats = {}
    for family in ("origen", "hill"):
        c = Counter()
        for r in selected:
            if r["family"] != family:
                continue
            key = r["key"]
            if family == "origen":
                before = index[family, r["seed"], bool(r["T"])]
                assert before["raw"] == r["raw"]
                a = classify(before, "334R")
            else:
                q = trial[key]
                pred = (
                    (float(q["t90"]), float(q["at"]), int(q["side"]), None, None)
                    if q["t90"]
                    else None
                )
                a = score(r, pred)
            b = classify(r, "334R")
            for s in ("valid", "joint", "false", "large", "early"):
                c["before_" + s] += a.get(s, 0)
                c["after_" + s] += b.get(s, 0)
                c["added_" + s] += int(b.get(s, 0) and not a.get(s))
                c["removed_" + s] += int(a.get(s, 0) and not b.get(s))
            if not b.get("controlFP"):
                continue
            p = twin[key]
            paired = active[p["key"]]
            t = float(r["334R_t90"]) + float(r["334R_onset"]) - float(r["start"])
            at = float(r["334R_at"]) - float(r["start"])
            out.append(
                {
                    "key": key,
                    "seed": r["seed"],
                    "family": family,
                    "pairedT": paired["T"],
                    "limit": r["limit"],
                    "opticalCross": full[key]["idealFull"],
                    "dated": t,
                    "emitted": at,
                    "firstDifferent": p["first"],
                    "persistent": p["one"],
                    "timeBeforeDifference": not p["first"] or t < float(p["first"]),
                    "alsoWithoutRamp": bool(a.get("false")),
                    "pairedEstimate": paired["334R_t90"],
                }
            )
        stats[family] = dict(c)
    with (ROOT / "Alarmas340.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    stats["main"] = {
        "hands": len({r["seed"] for r in out}),
        "alarms": len(out),
        "optical": sum(bool(r["opticalCross"]) for r in out),
        "before": sum(r["timeBeforeDifference"] for r in out),
        "alsoWithoutRamp": sum(r["alsoWithoutRamp"] for r in out),
    }
    (ROOT / "Diagnostico340.json").write_text(json.dumps(stats, indent=2) + "\n")
    print(stats)


if __name__ == "__main__":
    main()
