"""Validación de la clasificación óptica. Solo la auditoría consulta el CRF real."""

import json
import sys
from collections import defaultdict

import numpy as np

from evaluar451 import HERE, SOURCES, WORK, dump, metrics


def report(records, scores):
    out = defaultdict(list)
    for r in records:
        v = scores[r["key"]]
        out[r["crf"]].append(v)
    data = []
    for crf, values in out.items():
        if crf in (18, 28):
            data.extend({"crf": crf, "score": x} for x in values)
    result = metrics(data)
    for q, values in out.items():
        numeric = [x for x in values if x is not None]
        result[str(q)] = {
            "n": len(values),
            "missing": len(values) - len(numeric),
            "high": sum(x >= 0.5 for x in numeric),
            "median": float(np.median(numeric)) if numeric else None,
        }
    return result


def inspect(tag):
    from banco454 import GROUPS

    ids = [SOURCES["454"] / f"meta/{s}.json" for s in GROUPS[tag]]
    rr = [r for p in ids for r in json.loads(p.read_text())]
    ss = json.loads((WORK / f"optica454_{tag}.json").read_text())
    assert len(rr) == len(ss) == 9 * len(ids)
    return report(rr, ss)


if __name__ == "__main__":
    if len(sys.argv) == 1:
        results = {}
        for name in ("436R", "442", "444"):
            rr = [
                r
                for p in sorted((SOURCES[name] / "meta").glob("31*.json"))
                for r in json.loads(p.read_text())
            ]
            ss = json.loads((WORK / f"optica{name}.json").read_text())
            assert len(rr) == len(ss)
            results[name] = report(rr, ss)
        results["454_desarrollo"] = inspect("desarrollo")
        dump(HERE / "Historicos451.json", results)
    elif sys.argv[1:] == ["--evaluar"]:
        dump(
            HERE / "Evaluacion451.json", {k: inspect(k) for k in ("examen", "replica")}
        )
    else:
        raise ValueError("Opción no reconocida")
