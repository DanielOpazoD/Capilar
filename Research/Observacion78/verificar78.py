"""Auditoría reproducible de las cifras publicadas. No requiere PyTorch ni NumPy."""

import csv
import json
import hashlib
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / name).read_text())


def sha(name):
    return hashlib.sha256((HERE / name).read_bytes()).hexdigest()


def main():
    if not __debug__:
        raise RuntimeError("Ejecutar sin -O")
    for p, h in read("Sello.json").items():
        if not p.startswith("../"):
            assert sha(p) == h
    cards = read("Entrenamiento.json")
    assert len(cards) == 27
    for i, c in enumerate(cards):
        assert c["index"] == i and c["sha256"] == sha(f"pesos/color{i}.npz")
    rows = list(csv.DictReader((HERE / "Comparacion.csv").open()))
    assert len(rows) == len({r["key"] for r in rows}) == 2240
    assert len({r["seed"] for r in rows}) == 200
    assert sum(bool(r["T"]) for r in rows) == 400
    report = read("Resultados.json")
    false = {}
    for k in ("76", "77C", "78"):
        err = []
        false[k] = set()
        for r in rows:
            if r["77C_seconds"]:
                assert r["78_seconds"] == r["77C_seconds"]
            if r["76_seconds"]:
                assert r["77C_seconds"] == r["76_seconds"]
            v = r[k + "_seconds"]
            good = bool(
                v
                and r["T"]
                and float(r["at"]) + 1.0e-7 >= float(r["start"]) + float(r["T"])
            )
            if v and not good:
                false[k].add(r["key"])
            assert str(good) == r[k + "_valid"]
            assert str(r["key"] in false[k]) == r[k + "_fp"]
            if good:
                err.append(abs(float(v) - float(r["T"])))
            assert r[k + "_hit"] == str(good and err[-1] < 0.5)
        a = report[k]
        assert a["fp"] == len(false[k]) and a["valid"] == len(err)
        assert sum(e < 0.5 for e in err) == a["hit"] and math.isclose(
            sum(err) / len(err), a["mae"]
        )
    assert len(false["78"] - false["77C"]) == report["newFP"]
    assert report["added"] == report["gain"] == 1
    assert report["passes"] is False
    assert len(false["78"]) == len(false["77C"]) == 5
    assert read("Riesgo.json")["all"]["78"]["handsNew"] == 0
    check = read("Relectura.json")
    assert len({r["key"] for r in check}) == len(check) == 22
    assert all(abs(v) < 1 / 30 for r in check for v in r["diff"].values())
    assert {r["key"] for r in rows if r["78_seconds"] and not r["77C_seconds"]} <= {
        r["key"] for r in check if "78" in r["diff"]
    }
    audit = read("Diagnostico.json")
    assert sum(audit["cruces"].values()) == 400
    assert sum(audit["controles"].values()) == 1840
    slow = [r for r in rows if r["T"] and float(r["T"]) >= 6]
    assert len(slow) == sum(audit["lentos"].values()) == 200
    assert sum(r["78_valid"] == "True" for r in slow) == 10
    assert sum(audit["motivos"]["lento"].values()) == audit["lentos"]["consenso"]
    assert read("Ajuste.json")["source"] == sha("ajuste78.py")
    twins = list(csv.DictReader((HERE / "Gemelos.csv").open()))
    assert len(twins) == len({r["id"] for r in twins}) == 3000
    s = read("Escalera.json")["9.75"]["luz"]
    assert (
        sum(abs(float(r["T"]) - float(r["median"])) < 0.5 for r in twins)
        == s["oracle"]["hit"]
    )
    assert [
        sum(float(r[k]) >= 0.9 for r in twins) for k in ("pStop", "pLight", "pActive")
    ] == s["diagnostic90"]["falseByArm"]
    print("Comprobadas 27 redes, 2.240 registros y 3.000 familias de sensores.")


if __name__ == "__main__":
    main()
