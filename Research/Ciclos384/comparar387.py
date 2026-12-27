"""Diagnóstico de desarrollo. No abre archivos de evaluación."""

import json
from pathlib import Path

from politica375 import evaluate as prev

from metricas388 import READERS, compare, mark, tally

Y = Path(__file__).resolve().parents[2] / "build/ciclos384"


def read():
    rows = json.loads((Y / "previos.json").read_text())
    pred = json.loads((Y / "pred.json").read_text())
    assert len(rows) == len(pred) == 6944
    b = json.loads((Y / "prior.json").read_text())
    for i, (r, a) in enumerate(zip(rows, pred, strict=True)):
        r["group"] = (
            "anterior"
            if i < 3904
            else "370"
            if i < 5264
            else "376"
            if i < 6104
            else "382"
        )
        r["b"] = b[i]
        r["a"] = a
        r["v"] = prev(r["old"], r["m"], r["p"], r["e"], r["f"])[0]["final"]
    return rows


def score(r, v):
    row = {"T": r["T"], "start": r["start"]}
    for f in ("side", "at", "t"):
        x = v[f] if v else None
        row["tmp_" + f] = str(x) if x is not None else ""
    return mark(row, "tmp")


def inspect(rows, fn):
    for r in rows:
        v = fn(r["old"], r["m"], r["p"], r["e"], r["f"], r["b"], r["a"])[0]
        assert set(v) >= set(READERS)
        r["stats"] = {k: score(r, u) for k, u in v.items() if k in READERS}
    out = {}
    for g in ("anterior", "370", "376", "382", "todo"):
        u = [r for r in rows if g == "todo" or r["group"] == g]
        slow = [r for r in u if (r["T"] or 0) >= 6]
        out[g] = {
            "all": {k: tally(u, k) for k in READERS},
            "slow": {k: tally(slow, k) for k in READERS},
            "changes": {
                k: compare(u, "final", k)
                for k in ("base", "principal", "revisada", "anterior", "previa")
            },
        }
    return out


if __name__ == "__main__":
    from politica387 import evaluate

    rows = read()
    d = inspect(rows, evaluate)
    print(json.dumps(d, indent=2))
