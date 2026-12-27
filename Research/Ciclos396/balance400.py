"""Análisis descriptivo posterior al sello, sin seleccionar otra política."""

import json
from collections import Counter

from metricas400 import HERE, bootstrap, compare, mark, read


def report(rows):
    idx = {r["key"]: r for r in rows}
    pairs = json.loads((HERE / "Pixeles400b.json").read_text())["pairs"]
    results = {}
    for ref in ("anterior", "referencia"):
        rr = [dict(r, stats=dict(r["stats"], anterior=r["stats"][ref])) for r in rows]
        common = [
            r
            for r in rows
            if r["T"]
            and float(r["T"]) < 8
            and r["stats"][ref].get("valid")
            and r["stats"]["final"].get("valid")
        ]

        def changes(subset, ref=ref):
            hands = Counter()
            for r in subset:
                hands[r["seed"]] += r["stats"]["final"].get("joint", 0) - r["stats"][
                    ref
                ].get("joint", 0)
            return {
                "better": sum(d > 0 for d in hands.values()),
                "same": sum(d == 0 for d in hands.values()),
                "worse": sum(d < 0 for d in hands.values()),
            }

        results[ref] = {
            "bootstrap": bootstrap(rr),
            "common": compare(common, "final", ref),
            "hands": changes([r for r in rr if r["T"] and float(r["T"]) < 8]),
        }
    groups = {}
    for low, high in [(6, 7), (7, 7.5), (7.5, 8), (8, 8.5), (8.5, 10)]:
        rr = [r for r in rows if r["T"] and low <= float(r["T"]) < high]
        entry = {"n": len(rr), "hands": len({r["seed"] for r in rr})}
        for k in ("anterior", "referencia", "final"):
            summary = Counter()
            for r in rr:
                summary.update(mark(r, k))
            entry[k] = {
                f: summary[f]
                for f in ("valid", "joint", "long", "under", "over", "answer")
            }
        groups[str(low)] = entry
    alarms = []
    for p in pairs:
        a, b = idx[p["key"]], idx[p["control"]]
        if not b["stats"]["final"].get("fp"):
            continue

        def scores(r):
            return {
                k: r[k]
                for k in (
                    "key",
                    "anterior_side",
                    "referencia_side",
                    "final_side",
                    "final_t",
                    "decision",
                    "Pshort",
                    "Plong",
                    "Ps",
                    "conjunto_event",
                    "conjunto_p8",
                    "qsupport",
                )
            }

        alarms.append(
            {
                "seed": p["seed"],
                "T": p["T"],
                "limit": p["limit"],
                "first": p["firstDifferentFrame"],
                "arrival": scores(a),
                "stop": scores(b),
                "pairedUseful": bool(a["stats"]["final"].get("useful")),
            }
        )
    return {"versus": results, "bands": groups, "stops": alarms}


if __name__ == "__main__":
    result = report(read())
    (HERE / "Balance400.json").write_text(
        json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    )
