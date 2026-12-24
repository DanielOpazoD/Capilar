"""Diagnóstico con la verdad simulada. Ningún lector puede acceder a este módulo."""

import json
from collections import Counter

from metricas436 import HERE, read


def audit(rows):
    clocks = (
        "median430",
        "conjunto_before",
        "conjunto_anchored",
        "time432",
        "shortTime432",
        "time435",
        "before435",
    )
    counts = Counter()
    for r in rows:
        t = float(r["T"])
        assert 6 <= t < 8
        hits = {k: 0 < float(r[k]) < 8 and abs(t - float(r[k])) < 0.5 for k in clocks}
        category = (
            "correct"
            if r["stats"]["final"].get("joint")
            else ("error" if r["final_t"] else "abstain")
        )
        counts[category] += 1
        counts[category + "_any"] += int(any(hits.values()))
        counts[category + "_none"] += int(not any(hits.values()))
        for k, ok in hits.items():
            counts[k] += int(ok)
        counts["any"] += int(any(hits.values()))
        if category == "abstain":
            counts["reason_" + r["decision"]] += 1
    return {"n": len(rows), **counts}


def report():
    rows = read()
    chosen = [r for r in rows if 6 <= float(r["T"] or 0) < 8]
    result = {"all": audit(chosen)}
    for k in ("crf", "family", "light", "glove", "band"):
        result[k] = {
            v: audit([r for r in chosen if r[k] == v])
            for v in sorted({r[k] for r in chosen})
        }
    lookup = {r["key"]: r for r in rows}
    pairs = json.loads((HERE / "Pixeles436b.json").read_text())["pairs"]
    result["falsePositives"] = []
    for p in pairs:
        pos, neg = lookup[p["key"]], lookup[p["control"]]
        if not neg["stats"]["final"].get("controlFP"):
            continue
        result["falsePositives"].append(
            {
                k: p[k]
                for k in (
                    "key",
                    "control",
                    "T",
                    "limit",
                    "crf",
                    "family",
                    "light",
                    "motion",
                    "glove",
                    "sameFile",
                    "sameThroughT90",
                    "afterT90",
                )
            }
            | {
                k: [r[k] for r in (pos, neg)]
                for k in (
                    "event430",
                    "cross432",
                    "joint432",
                    "cross433",
                    "lost434",
                    "final_t",
                )
            }
        )
    (HERE / "Limites436.json").write_text(
        json.dumps(result, indent=1, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    report()
