"""Comparar la rama que únicamente revisa fechas. Reproducible sin PyTorch."""

import json
from comparar227 import ROOT, group, series, report, strata
from respaldo226 import bounded
from adicional import digest, SEEDS


def evaluate(rows):
    for r in rows:
        result = bounded(r)
        if "fecha" in r:
            assert r["fecha"] == result
        r["fecha"] = result
        assert bool(result) == bool(r["220"])
        if result:
            assert all(result[k] == r["220"][k] for k in ["onset", "at"])
    scores = {k: report(rows, k) for k in ["220", "226", "fecha"]}
    a, b = scores["220"], scores["fecha"]
    assert a["false"] == b["false"] and a["valid"] == b["valid"]
    return scores


def check():
    for k, v in group("SelloAdicional").items():
        assert digest(ROOT / k) == v
    rows, _, full = series()
    new = group("Adicional")
    assert len(new) == 288 and {r["seed"] for r in new} == set(SEEDS)
    assert {r["seed"] for r in new}.isdisjoint(r["seed"] for r in full)
    assert {r["key"] for r in new}.isdisjoint(r["key"] for r in full)
    assert len({r["key"] for r in new}) == 288
    result = dict(
        posthoc={k: evaluate(v) for k, v in strata(rows).items()},
        archive=evaluate(full),
        extra=evaluate(new),
        normal=evaluate([r for r in new if r["seed"] < 12500000]),
        slow=evaluate([r for r in new if r["seed"] > 12500000]),
    )
    a, b = result["extra"]["220"], result["extra"]["fecha"]
    result["pass"] = (
        b["hit"] > a["hit"] and b["mae"] <= a["mae"] and b["large"] <= a["large"]
    )
    return result


if __name__ == "__main__":
    z = check()
    p = ROOT / "Confirmacion.json"
    if not p.exists():
        p.write_text(json.dumps(z, indent=1, allow_nan=False) + "\n")
    assert json.loads(p.read_text()) == z
    print(z["extra"], z["pass"])
