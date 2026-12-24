"""Auditoría posterior por pares de la misma secuencia antes de codificar."""

import json
from collections import defaultdict

import numpy as np

from metricas442 import HERE, read


def evaluate(rows):
    d = defaultdict(dict)
    for r in rows:
        key = tuple(r[k] for k in ("seed", "family", "case", "light", "motion"))
        assert r["crf"] not in d[key]
        d[key][r["crf"]] = r
    assert len(d) == 480 and all(set(x) == {"18", "28"} for x in d.values())
    rng = np.random.default_rng(442)
    strata = defaultdict(dict)
    for r in rows:
        strata[r["tag"], r["band"]][r["seed"]] = 1
    result = {}
    for task in ["slow_correct", "all_useful", "fp"]:
        field = {"slow_correct": "joint", "all_useful": "useful", "fp": "fp"}[task]
        byhand = defaultdict(int)
        changes = []
        for key, p in d.items():
            t = float(p["18"]["T"] or 0)
            assert p["18"]["T"] == p["28"]["T"]
            if task == "slow_correct" and not 6 <= t < 8:
                continue
            if (task == "fp") != (t == 0):
                continue
            a, b = [r["stats"]["final"].get(field, 0) for r in (p["18"], p["28"])]
            byhand[key[0]] += a - b
            changes.append((a, b))
        sample = np.zeros(10000)
        for hands in strata.values():
            v = np.array([byhand[k] for k in hands])
            sample += rng.choice(v, (10000, len(v))).sum(1)
        result[task] = {
            "n": len(changes),
            "both": changes.count((1, 1)),
            "only18": changes.count((1, 0)),
            "only28": changes.count((0, 1)),
            "hands18": sum(i > 0 for i in byhand.values()),
            "hands28": sum(i < 0 for i in byhand.values()),
            "delta18minus28": sum(byhand.values()),
            "bounds": np.percentile(sample, [2.5, 97.5]).tolist(),
        }
    return result


if __name__ == "__main__":
    report = evaluate(read())
    print(report)
    (HERE / "Codificacion442.json").write_text(json.dumps(report, indent=1) + "\n")
