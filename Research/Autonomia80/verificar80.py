"""Auditoría replicable con Python estándar. No necesita GPU."""

import csv, hashlib, json, math
from pathlib import Path

root = Path(__file__).resolve().parent


def read(name):
    return json.loads((root / (name + ".json")).read_text())


def sha(path):
    return hashlib.sha256((root / path).read_bytes()).hexdigest()


def check(rows, t):
    false = {}
    for k in ("79", "80", "denso"):
        false[k] = set()
        errors = []
        for r in rows:
            if r["79_seconds"]:
                assert r["80_seconds"] == r["79_seconds"] and r["80_at"] == r["79_at"]
            else:
                assert r["80_seconds"] == r["denso_seconds"]
            sec = r[k + "_seconds"]
            if sec:
                assert 0 < float(sec) <= 10
            ok = bool(
                sec
                and r["T"]
                and float(r[k + "_at"]) + 1e-7 >= float(r["T"]) + float(r["start"])
            )
            if sec and not ok:
                false[k].add(r["key"])
            assert (
                str(ok) == r[k + "_valid"] and str(bool(sec and not ok)) == r[k + "_fp"]
            )
            if ok:
                errors.append(abs(float(sec) - float(r["T"])))
            assert str(ok and errors[-1] < 0.5) == r[k + "_hit"]
        a = t[k]
        assert len(errors) == a["valid"] and sum(x < 0.5 for x in errors) == a["hit"]
        assert len(false[k]) == a["fp"] and len(rows) == a["total"]
        assert sum(bool(r["T"]) for r in rows) == a["crossings"]
        if errors:
            assert math.isclose(sum(errors) / len(errors), a["mae"])
    assert len(false["80"] - false["79"]) == t["newfp"]
    return false["80"] - false["79"]


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Activar comprobaciones de Python")
    for name, h in read("Sello").items():
        assert sha(name) == h
    cards = read("Entrenamiento")
    assert len(cards) == 18
    for i, c in enumerate(cards):
        assert i == c["index"] and sha("pesos/color%d.npz" % i) == c["sha256"]
        assert c["model"] == sha("red80.py") and c["program"] == sha("entrenar80.py")
    rows = list(csv.DictReader((root / "Comparacion.csv").open()))
    t = read("Resultados")
    assert len({r["key"] for r in rows}) == len(rows) == 940
    originals = [r for r in rows if not r["paired"]]
    assert len(originals) == 600 and len({r["seed"] for r in originals}) == 100
    check(originals, t["total"])
    check([r for r in originals if float(r["T"] or 0) >= 6], t["slow"])
    for g in ("replica", "examen"):
        check([r for r in originals if r["group"] == g], t[g])
    for g in ("codec", "normal", "estres"):
        check([r for r in rows if r["arm"] == g], t[g])
    assert check(rows, t["all"]) == set(t["newFPs"])
    assert {r["key"] for r in rows if r["80_seconds"] or r["denso_seconds"]} <= {
        r["key"] for r in read("Relectura")
    }
    print("Integridad y métricas verificadas en 940 películas y 18 modelos")
