"""Comprobación independiente del informe y de falsos por identidad. Solo biblioteca estándar."""

import csv
import hashlib
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent


def check():
    report = json.loads((HERE / "Resultados.json").read_text())
    records = list(csv.DictReader((HERE / "Comparacion.csv").open()))
    assert (
        len(records) == 4032
        and len({(r["group"], r["name"], r["key"]) for r in records}) == 4032
    )
    for group, n in [("ciega77", 160), ("replica77", 200), ("total", 360)]:
        rows = [r for r in records if r["group"] == group or group == "total"]
        assert len(rows) == n * 56 // 5 and len({r["seed"] for r in rows}) == n
        assert sum(bool(r["T"]) for r in rows) == 2 * n
        previous = set()
        for label in ["76", "Local", "SoloTiempo", "SoloAdmision", "77"]:
            errors = []
            fp = set()
            for i, r in enumerate(rows):
                v = r[label + "_seconds"]
                true = r["T"]
                assert not r["76_seconds"] or v
                # SoloTiempo y Local conservan la primera emisión. Las ampliaciones no se cuentan en ellos.
                valid = bool(
                    v
                    and true
                    and float(r["at"]) + 1e-7 >= float(r["start"]) + float(true)
                )
                assert str(valid) == r[label + "_valid"]
                if v and not valid:
                    fp.add(i)
                assert str(i in fp) == r[label + "_fp"]
                if valid:
                    err = abs(float(v) - float(true))
                    errors.append(err)
                    assert math.isclose(err, float(r[label + "_error"]), abs_tol=1e-8)
                assert str(valid and errors[-1] < 0.5) == r[label + "_hit"]
            if label == "76":
                previous = fp
            ref = report[group][label]
            assert (
                len(errors),
                sum(e < 0.5 for e in errors),
                len(fp),
                len(fp - previous),
            ) == (ref["valid"], ref["hit"], ref["fp"], ref["newFP"])
            assert math.isclose(sum(errors) / len(errors), ref["mae"], abs_tol=1e-8)
            assert math.isclose(len(errors) / (n * 2), ref["coverage"])
    cards = json.loads((HERE / "Entrenamiento.json").read_text())
    assert len(cards) == 27
    for i, c in enumerate(cards):
        assert (
            c["index"] == i
            and hashlib.sha256(
                (HERE / "pesos" / f"color{i}.npz").read_bytes()
            ).hexdigest()
            == c["sha256"]
        )
    print("Verificados 4.032 registros, cinco lectores y 27 redes.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Ejecutar sin -O")
    check()
