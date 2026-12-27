"""Auditar el CSV entregado solo con la biblioteca estándar de Python."""

import csv
import hashlib
import json
from collections import defaultdict
from math import isclose
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if ROOT.name == "codigo" and not (ROOT / "Resultados.json").exists():
    ROOT = ROOT.parent


def main():
    report = json.loads((ROOT / "Resultados.json").read_text())
    assert (
        report["policy"]
        == hashlib.sha256((ROOT / "Politica.json").read_bytes()).hexdigest()
    )
    groups = defaultdict(list)
    seen = set()
    hands = set()
    old = set()
    for row in csv.DictReader((ROOT / "Comparacion.csv").open(newline="")):
        g, name, key = identity = tuple(row[k] for k in ("group", "name", "key"))
        assert identity not in seen
        seen.add(identity)
        kind = name if name in ("temprana", "reto") else "ordinarios"
        item = {"id": identity, "positive": bool(row["T"])}
        for label in ("74B", "75C", "76"):

            def fetch(k):
                return row[label + "_" + k]

            emits = bool(fetch("seconds"))
            ok = (
                emits
                and bool(row["T"])
                and float(row["at"]) + 1e-7 >= float(row["start"]) + float(row["T"])
            )
            fp = emits and not ok
            error = abs(float(fetch("seconds")) - float(row["T"])) if ok else None
            hit = ok and error < 0.5
            assert [fetch(k) for k in ("valid", "fp", "hit")] == list(
                map(str, (ok, fp, hit))
            )
            if emits:
                assert 0 < float(fetch("seconds")) <= 10
            if ok:
                assert isclose(error, float(fetch("error")), abs_tol=1e-9)
            item[label] = dict(valid=ok, fp=fp, hit=hit, error=error)
        if row["75C_seconds"]:
            assert row["76_seconds"]
        groups[g, kind].append(item)
        if g in ("prueba76", "replica76"):
            hands.add(int(row["seed"]))
            groups["nuevas", kind].append(item)
        else:
            old.add(int(row["seed"]))
    assert len(seen) == 42976 and len(hands) == 320 and hands.isdisjoint(old)
    new = set()
    for (g, kind), items in groups.items():
        stats = report["groups"][g][kind]
        for label in ("74B", "75C", "76"):
            z = stats[label]
            assert z["total"] == len(items) and z["crossings"] == sum(
                r["positive"] for r in items
            )
            for k in ("valid", "fp", "hit"):
                assert z[k] == sum(r[label][k] for r in items), (g, kind, label, k)
            if z["valid"]:
                mae = sum(r[label]["error"] or 0 for r in items) / z["valid"]
                assert isclose(z["mae"], mae)
                assert isclose(z["precision"], z["hit"] / z["valid"])
                assert isclose(z["coverage"], z["valid"] / z["crossings"])
        ids = {r["id"] for r in items if r["76"]["fp"] and not r["75C"]["fp"]}
        assert ids == {tuple(a) for a in stats["newFP"]}
        new.update(ids)
        new.update(r["id"] for r in items if r["76"]["fp"] and not r["74B"]["fp"])
    assert report["safe"] == (not new)
    accepted = not new
    for g in ("prueba76", "replica76"):
        s = report["groups"][g]["ordinarios"]
        for ref in ("74B", "75C"):
            a, b = s[ref], s["76"]
            accepted = (
                accepted
                and b["valid"] > a["valid"]
                and b["hit"] > a["hit"]
                and b["mae"] <= a["mae"]
                and b["precision"] >= a["precision"]
            )
    assert accepted == report["passed"]
    print(
        len(seen), "registros revisados,", len(new), "falsos nuevos. Aprobado", accepted
    )


if __name__ == "__main__":
    main()
