"""Información de una película aislada para una decisión útil en el simulador."""

import json
from collections import Counter

import numpy as np

from metricas388 import HERE, compare, load, tally


def summarize(rows):
    u = [r for r in rows if int(r["valid"])]

    def v(k):
        return np.array([float(r["conjunto_" + k]) for r in u])

    t = np.array([float(r["T"] or 0) for r in u])
    double = np.array([r["family"] == "doble" for r in u])
    kinetic = np.array([r["case"] != "nula" for r in u])
    p = v("event")
    score = v("utility")
    long = v("best") >= 8
    useful = (t > 0) & np.where(long, t >= 8, (t < 8) & (abs(t - v("best")) < 0.5))
    bins = []
    for lo in [0, 0.2, 0.4, 0.6, 0.8]:
        mask = (score >= lo) & ((score < lo + 0.2) if lo < 0.8 else (score <= 1))
        bins.append(
            {
                "lower": lo,
                "n": int(mask.sum()),
                "forecast": float(score[mask].mean()) if mask.any() else None,
                "success": int((mask & useful).sum()),
                "controls": int((mask & (t == 0)).sum()),
            }
        )
    assert sum(b["n"] for b in bins) == len(u)
    return {
        "n": len(rows),
        "profiles": len(u),
        "bins": bins,
        "score_brier": float(((useful - score) ** 2).mean()),
        "double_n": int(kinetic.sum()),
        "double_correct": int(np.sum(((v("double") >= 0.5) == double) & kinetic)),
        "double_brier": float(((double - v("double")) ** 2)[kinetic].mean()),
        "average_scatter": float(v("scatter").mean()),
        "mean_event": float(p.mean()),
    }


def main():
    rr = load("Evaluacion388.csv")
    slow = [r for r in rr if float(r["T"] or 0) >= 6]
    data = {"tables": {}, "forecast": {}}
    for name, rows in (
        ("all", rr),
        ("slow", slow),
        ("target", [r for r in slow if float(r["T"]) < 8]),
        ("late", [r for r in slow if float(r["T"]) >= 8]),
        ("fast", [r for r in rr if 0 < float(r["T"] or 0) < 6]),
    ):
        data["tables"][name] = {
            k: tally(rows, k) for k in ["anterior", "previa", "final"]
        }
        data["tables"][name]["changes"] = {
            k: compare(rows, "final", k) for k in ["anterior", "previa"]
        }
    for name, rows in (
        ("principal", [r for r in rr if r["tag"] != "estres"]),
        ("estres", [r for r in rr if r["tag"] == "estres"]),
        ("all", rr),
    ):
        data["forecast"][name] = summarize(rows)
    data["alarms"] = dict(
        Counter(
            r["family"] + "." + r["light"] + "." + r["case"]
            for r in rr
            if r["stats"]["final"].get("fp")
        )
    )
    (HERE / "Informacion388.json").write_text(
        json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    )
    return data


if __name__ == "__main__":
    main()
