"""Comprobar diagnósticos y enumerar los cambios respecto al 190."""

from comparar197 import ROOT, read, compare
from collections import Counter
import numpy as np


def check():
    rows = read(ROOT / "Lecturas.json")
    extra = read(ROOT / "Transferencia.json")
    reg = read(ROOT / "Regresion.json")
    counter = read(ROOT / "Contraste.json")["rows"]
    assert len(set(r["seed"] for r in rows + extra + reg + counter)) == 360
    assert len(set(r["key"] for r in rows + extra + reg + counter)) == 2448
    assert sum(r["idx"] is None for r in rows) == 14
    a = read(ROOT / "Relectura.json")
    assert len(a) == len(set(r["key"] for r in a)) == 39
    assert all(r["maxDelta"] < 0.001 for r in a)
    assert {r["key"] for r in rows if r["196"] and not r["178"]} <= {
        r["key"] for r in a
    }
    origin = read(ROOT / "Origen.json")
    individual = read(ROOT / "PrefijoIndividual.json")
    assert origin["summary"] == dict(n=382, original=184, fixed=0)
    assert len(origin["details"]) == 382
    assert sum(d["original"] > 0 for d in origin["details"]) == 184
    assert all(d["fixed"] == 0 for d in origin["details"])
    earlier = {
        (d["left"], d["right"]): d["original"]
        for d in origin["details"]
        if d["windows"]
    }
    assert len(earlier) == len(individual["details"]) == 304
    assert all(
        d["before"] == earlier[(d["left"], d["right"])] for d in individual["details"]
    )
    kept = [d for d in individual["details"] if d["after"] is not None]
    assert len(kept) == 284 and sum(d["before"] > 0 for d in kept) == 172
    assert all(d["after"] == 0 for d in kept)
    changes = []
    for r in rows:
        assert bool(r["196"]) == bool(r["190"])
        if r["196"]:
            e, f = [compare(r, k)[0] for k in ("190", "196")]
            assert np.isfinite([e, f]).all()
            if (e < 0.5) != (f < 0.5) or f >= 1:
                changes.append(
                    dict(
                        key=r["key"],
                        bank=r["bank"],
                        seed=r["seed"],
                        slot=r["slot"],
                        T=r["T"],
                        err190=r["190"]["t90"] - r["T"],
                        err196=r["196"]["t90"] - r["T"],
                        kind="grave" if f >= 1 else "gana" if f < 0.5 else "pierde",
                    )
                )
    assert Counter(d["kind"] for d in changes) == dict(gana=2, pierde=4, grave=3)
    assert all(
        r["196"] is None or r["T"] is not None for r in rows + extra + reg + counter
    )
    assert all(compare(r, "196")[1] == False for r in rows + extra + reg + counter)
    print("Verificadas 2.448 lecturas, 39 relecturas y dos controles del registro.")
    return changes


if __name__ == "__main__":
    import json

    changes = check()
    p = ROOT / "Cambios.json"
    if p.exists():
        assert read(p) == changes
    else:
        p.write_text(json.dumps(changes, indent=2, allow_nan=False) + "\n")
