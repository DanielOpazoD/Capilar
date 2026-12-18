"""Reconstruir 75C por identidad a partir del registro de B y de las seis perturbaciones."""

import csv
import json
from collections import defaultdict
from math import isclose
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent


def run():
    audit = json.loads((HERE / "ResultadosC.json").read_text())

    def ident(r):
        return r["group"], r["name"], r["key"]

    tests = {ident(row): row for row in audit["affected"]}
    n = len(tests)
    assert n == len(audit["affected"])
    new = []
    votes = defaultdict(list)
    total = 0
    with (HERE / "ComparacionB.csv").open() as f:
        for row in csv.DictReader(f):
            key = ident(row)
            total += 1
            valid = row["75B_valid"] == "True"
            fp = row["75B_fp"] == "True"
            hit = row["75B_hit"] == "True"
            if row["why"] == "juez de color" and row["75B_seconds"]:
                z = tests.pop(key)
                assert not row["74B_seconds"] and len(z["trials"]) == 6
                assert z["kept"] == all(
                    p["vote"] >= 1.15
                    and p["upper"] < 0.095
                    and abs(p["t"] - z["baseline"]) < 0.50
                    for p in z["trials"]
                )
                if not z["kept"]:
                    valid = fp = hit = False
            if fp and row["74B_fp"] != "True":
                new.append(key)
            part = key[1] if key[1] in ("temprana", "reto") else "ordinarios"
            votes[key[0], part].append(
                (valid, hit, fp, float(row["75B_error"]) if valid else None)
            )
    assert not tests and total == 39392 and audit["safety"] == (not new)
    for (group, part), items in votes.items():
        v = audit["groups"][group][part]["75C"]
        assert [sum(a[i] for a in items) for i in range(3)] == [
            v["valid"],
            v["hit"],
            v["fp"],
        ]
        if v["valid"]:
            assert isclose(v["mae"], mean(a[3] for a in items if a[0]), abs_tol=1.0e-10)
    d = dict(
        rows=total,
        proposals=n,
        repeats=6 * n,
        kept=sum(z["kept"] for z in audit["affected"]),
        newFP=new,
        metrics=len(votes),
    )
    (HERE / "AuditoriaC.json").write_text(json.dumps(d, indent=2) + "\n")
    print(d)


if __name__ == "__main__":
    run()
