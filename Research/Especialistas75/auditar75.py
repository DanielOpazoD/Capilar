"""Reconstruir los resultados desde los CSV, sin importar el simulador ni las redes."""

import csv
import json
import math
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent


def read(p):
    with p.open() as f:
        yield from csv.DictReader(f)


def flag(x):
    assert x in ("True", "False", "0", "1")
    return x in ("True", "1")


def identity(r):
    return r["group"], r["name"], r["key"]


def audit(second):
    suffix = "B" if second else ""
    name = "75" + suffix
    ref = (
        HERE / "Comparacion.csv"
        if second
        else HERE.parent / "Revision74" / "ComparacionB.csv"
    )
    prev = {
        (identity(r)): r["74B_seconds" if second else "74_seconds"] for r in read(ref)
    }
    expected = json.loads((HERE / f"Resultados{suffix}.json").read_text())
    check = expected["groups"]
    cuts = defaultdict(Counter)
    errors = defaultdict(list)
    hands = defaultdict(set)
    changes = Counter()
    cases = set()
    new = []
    for r in read(HERE / f"Comparacion{suffix}.csv"):
        key = identity(r)
        assert key not in cases
        cases.add(key)
        if key in prev:
            assert prev.pop(key) == r["74B_seconds"]
        block = r["group"]
        hands[block].add(int(r["seed"]))
        part = r["name"] if r["name"] in ("reto", "temprana") else "ordinarios"
        if r["74B_seconds"]:
            assert r[name + "_seconds"]
            if second:
                assert r["74B_seconds"] == r[name + "_seconds"]
        for method in ("74B", name):
            idx = block, part, method
            count = cuts[idx]
            emitted = bool(r[method + "_seconds"])
            truth = bool(r["T"])
            early = flag(r[method + "_early"])
            if emitted:
                assert 0 < float(r[method + "_seconds"]) <= 10
                if not second:
                    assert early == (
                        truth
                        and float(r["at"]) + 1.0e-7 < float(r["T"]) + float(r["start"])
                    )
                elif not r["74B_seconds"]:
                    # El CSV B conserva etiquetas de anticipo. El control de at
                    # se vuelve a comprobar con el evento al ejecutar el lector.
                    assert not early or truth
                else:
                    assert flag(r["74B_early"]) == early
            else:
                assert not early
            valid = emitted and truth and not early
            fp = emitted and not valid
            assert flag(r[method + "_valid"]) == valid and flag(r[method + "_fp"]) == fp
            error = (
                abs(float(r[method + "_seconds"]) - float(r["T"])) if valid else None
            )
            if valid:
                errors[idx].append(error)
            hit = valid and error < 0.50
            assert flag(r[method + "_hit"]) == hit
            count.update(
                total=1,
                valid=int(valid),
                hit=int(hit),
                crossings=int(truth),
                controls=int(not truth),
                early=int(early),
                fp=int(fp),
            )
        if flag(r[name + "_fp"]) and not flag(r["74B_fp"]):
            new.append(key)
        if not r["74B_seconds"] and r[name + "_seconds"]:
            changes[block] += 1
    assert not prev and len(cases) == (39392 if second else 37600)
    for idx, totals in cuts.items():
        a, b, c = idx
        metrics = check[a][b][c]
        assert all(metrics[k] == v for k, v in totals.items())
        if errors[idx]:
            assert math.isclose(metrics["mae"], mean(errors[idx]), abs_tol=1e-10)
    for g, n in {"prueba75": 240, "replica75": 120, "extra75": 160}.items():
        if g == "extra75" and not second:
            continue
        assert len(hands[g]) == n and all(
            hands[g].isdisjoint(v) for k, v in hands.items() if k != g
        )
    assert expected["safety"] == (not new)
    return dict(
        rows=len(cases),
        added=changes,
        newFP=new,
        comparison=ref.name,
        metrics=len(cuts),
    )


if __name__ == "__main__":
    d = {"75": audit(False), "75B": audit(True)}
    (HERE / "Auditoria.json").write_text(
        json.dumps(d, indent=2, ensure_ascii=False) + "\n"
    )
    print({k: (v["rows"], len(v["newFP"])) for k, v in d.items()})
