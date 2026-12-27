"""Auditoría sin dependencias externas de la segunda cohorte y del reanálisis."""

import csv, hashlib, json, math
from pathlib import Path

root = Path(__file__).resolve().parent


def read(name):
    return json.loads((root / (name + ".json")).read_text())


def rows(name):
    return list(csv.DictReader((root / (name + ".csv")).open()))


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Se requieren aserciones")
    for k, v in read("Fijado").items():
        assert hashlib.sha256((root / k).read_bytes()).hexdigest() == v
    one = {r["key"]: r for r in rows("../Comparacion")}
    assert {r["key"] for r in rows("Confirmacion")}.isdisjoint(one)
    assert {r["seed"] for r in rows("Confirmacion")}.isdisjoint(
        {r["seed"] for r in one.values()}
    )
    for group, c, n in [
        ("Reanalisis", "ConcordanciaInicial", 940),
        ("Confirmacion", "ConcordanciaNueva", 600),
    ]:
        base = rows(group)
        cc = {r["key"]: r for r in rows(c)}
        assert len(base) == len(cc) == n
        assert len({r["seed"] for r in base}) == 100
        for r in base:
            key = r["key"]
            if group == "Reanalisis":
                for k in ["79", "80"]:
                    assert r[k + "_seconds"] == one[key][k + "_seconds"]
            r["80C_seconds"] = cc[key]["seconds"]
            r["80C_at"] = cc[key]["at"]
        main = [
            r for r in base if group == "Confirmacion" or not one[r["key"]]["paired"]
        ]
        slow = [r for r in main if float(r["T"] or 0) >= 6]
        assert len(main) == 600 and len(slow) == 100
        for label, items in [("total", main), ("all", base), ("slow", slow)]:
            for k in ("79", "80", "80B", "80C"):
                info = read(c if k == "80C" else group)[label][k]
                errs = []
                fp = 0
                for r in items:
                    if r[k + "_seconds"]:
                        if not r["T"] or float(r[k + "_at"]) + 1e-7 < float(
                            r["start"]
                        ) + float(r["T"]):
                            fp += 1
                        else:
                            errs.append(abs(float(r[k + "_seconds"]) - float(r["T"])))
                assert (len(errs), sum(v < 0.5 for v in errs), fp) == (
                    info["valid"],
                    info["hit"],
                    info["fp"],
                )
                assert math.isclose(sum(errs) / len(errs), info["mae"])
    assert {
        r["key"] for r in rows("Confirmacion") if r["80B_seconds"] or r["80_seconds"]
    } == {r["key"] for r in read("Revision")}
    print("Cohortes disjuntas y resultados de 79, 80, 80B y 80C verificados")
