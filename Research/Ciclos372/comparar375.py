"""Comparación descriptiva limitada a datos abiertos."""

import json
from pathlib import Path

from metricas376 import compare, mark, tally
from politica375 import opening

HERE = Path(__file__).resolve().parent
W = HERE.parents[1] / "build/ciclos372"


def rows():
    rr = json.loads((W / "abiertos.json").read_text())
    assert len(rr) == 5264
    for r in rr:
        r["sample"] = (
            "hist"
            if r["tag"] in ("Regresion", "Adicional")
            else "test370R"
            if int(r["seed"]) // 100000 == 287
            else "test370"
            if r["tag"] in ("examen", "replica", "estres")
            else "train"
        )
    return rr


def measure(r, v):
    row = {"T": r["T"], "start": r["start"]}
    for f in ("side", "at", "t"):
        a = v[f] if v else None
        row["tmp_" + f] = str(a) if a is not None else ""
    return mark(row, "tmp")


def compare_dev(rr, fun, log=True):
    for r in rr:
        old = r["old"]
        g = {
            "base": old["base"],
            "revisada": old["revisada"],
            "propuesta": fun(old["revisada"], r["m"], r["p"], r["e"], r["f"]),
        }
        r["stats"] = {k: measure(r, v) for k, v in g.items()}
    if not log:
        return
    for k in ("train", "hist", "test370", "test370R", "total"):
        u = [r for r in rr if k == "total" or r["sample"] == k]
        a = [r for r in u if (r["T"] or 0) >= 6]
        j = compare(u, "propuesta", "revisada")
        print(k, "new fp/under/over", j["plus_fp"], j["plus_under"], j["plus_over"])
        for m in ("revisada", "propuesta"):
            f = tally(a, m)
            t = tally(u, m)
            print(
                m,
                f["valid"],
                f["joint"],
                f["long"],
                round(f["mae"], 3),
                t["fp"],
                t["under"],
                t["over"],
            )


if __name__ == "__main__":
    compare_dev(rows(), lambda v, m, p, e, f: opening(v, m, p, e))
