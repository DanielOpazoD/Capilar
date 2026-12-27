"""Diagnóstico posterior por mano sin elegir parámetros ni modificar la política."""

import json
from collections import Counter, defaultdict

import numpy as np

from metricas388 import HERE, load


def detail(rows, key):
    u = [r for r in rows if float(r["T"] or 0) >= 6]
    v = [r for r in u if r["stats"][key].get("valid")]
    wrong = [r for r in v if not r["stats"][key].get("joint")]
    return {
        "n": len(u),
        "points": len(v),
        "pointHands": len({r["seed"] for r in v}),
        "hits": sum(r["stats"][key]["joint"] for r in v),
        "wrongByHand": dict(Counter(r["seed"] for r in wrong)),
        "earlyEstimate": sum(float(r[key + "_t"]) <= float(r["T"]) - 0.5 for r in v),
        "lateEstimate": sum(float(r[key + "_t"]) >= float(r["T"]) + 0.5 for r in v),
        "errorsAtLeastOne": sum(r["stats"][key]["large"] for r in v),
        "onsetMae": float(
            np.mean([abs(float(r["start"]) - float(r["origin"])) for r in v])
        )
        if v
        else None,
        "timeMae": float(np.mean([r["stats"][key]["error"] for r in v])) if v else None,
        "misses": len(u) - sum(r["stats"][key].get("answer", 0) for r in u),
    }


def paired(rows):
    hands = defaultdict(list)
    for r in rows:
        if 6 <= float(r["T"] or 0) < 8:
            hands[r["seed"]].append(r)
    res = {}
    for name in ("anterior", "previa"):
        d = []
        for group in hands.values():

            def delta(k, group=group):
                v = Counter()
                for r in group:
                    v.update(r["stats"][k])
                return [v[j] for j in ("valid", "joint", "error")]

            d.append([delta(name), delta("final")])
        a = np.array(d)
        rng = np.random.default_rng(388)
        boot = np.zeros((10000, 2, 3))
        strata = defaultdict(list)
        for j, g in enumerate(hands.values()):
            strata[g[0]["tag"], g[0]["band"]].append(j)
        for ids in strata.values():
            boot += a[rng.choice(ids, (len(boot), len(ids)))].sum(1)
        boot[:, :, 2] /= np.maximum(boot[:, :, 0], 1)
        change = boot[:, 1] - boot[:, 0]
        diff = a[:, 1, 1] - a[:, 0, 1]
        res[name] = {
            "hands": len(a),
            "gained": int(sum(diff > 0)),
            "lost": int(sum(diff < 0)),
            "ci95": {
                k: np.percentile(change[:, j], [2.5, 97.5]).tolist()
                for j, k in enumerate(("points", "hits", "mae"))
            },
        }
    return res


def main():
    rows = load("Evaluacion388.csv")
    parts = {
        tag: [r for r in rows if r["tag"] == tag]
        for tag in ("examen", "replica", "estres")
    }
    summary = {
        "slow": {
            k: {j: detail(rr, j) for j in ("anterior", "previa", "final")}
            for k, rr in parts.items()
        },
        "target": paired(rows),
    }
    fp = [r for r in rows if r["stats"]["final"].get("fp")]
    summary["fp"] = [
        {
            k: r[k]
            for k in (
                "seed",
                "tag",
                "family",
                "limit",
                "case",
                "light",
                "decision",
                "final_side",
                "final_t",
                "conjunto_event",
                "conjunto_p8",
            )
        }
        for r in fp
    ]
    summary["conditional"] = {}
    for tag, group in parts.items():
        measured = [
            r
            for r in group
            if float(r["T"] or 0) >= 6 and r["stats"]["final"].get("valid")
        ]
        values = {}
        for arm in ("normal", "doble", "pares", "ambos", "conjunto"):
            errors = [float(r[arm + "_median"]) - float(r["T"]) for r in measured]
            values[arm] = {
                "n": len(errors),
                "mae": float(np.mean(np.abs(errors))),
                "bias": float(np.mean(errors)),
                "inTolerance": sum(abs(e) < 0.5 for e in errors),
            }
        summary["conditional"][tag] = values
    summary["timeline"] = {}
    for k in ("anterior", "previa"):
        changes = Counter()
        for r in rows:
            if float(r["T"] or 0) < 6:
                continue
            a, b = r["stats"][k], r["stats"]["final"]
            if a.get("valid") and b.get("valid"):
                changes["common"] += 1
                changes["gainHit"] += max(0, b["joint"] - a["joint"])
                changes["loseHit"] += max(0, a["joint"] - b["joint"])
            elif a.get("valid"):
                changes["removed"] += 1
                changes["lostCorrect"] += a["joint"]
            elif b.get("valid"):
                changes["added"] += 1
                changes["addedCorrect"] += b["joint"]
        summary["timeline"][k] = dict(changes)
    (HERE / "Fallos388.json").write_text(
        json.dumps(summary, ensure_ascii=False, allow_nan=False, indent=2) + "\n"
    )
    return summary


if __name__ == "__main__":
    main()
