"""Segundo banco sin cambios de política ni dependencias de sus etiquetas para entrenar."""

from unittest.mock import patch
import json, csv
import torch
import examen79 as test
import datos79 as data
from inferir78 import HOME as ROOT
from inferir79 import HERE, sha

SECOND = "confirmacion79"


def first():
    rows = []
    with (HERE / "Comparacion.csv").open() as f:
        for row in csv.DictReader(f):
            r = {k: row[k] for k in ("group", "name", "key", "reason", "mode")}
            r.update(
                glove={"True": True, "False": False, "": None}[row["glove"]],
                signal=row["signal"] == "True",
                seed=int(row["seed"]),
            )
            for k in (
                "T",
                "start",
                "onset",
                "confidence",
                *[
                    n + p
                    for n in ("reloj", "ref78", "camara", "zonas", "mezcla")
                    for p in ("_med", "_p")
                ],
            ):
                r[k] = float(row[k]) if row[k] else None
            for name in test.LABELS:
                r[name] = {
                    k: row[name + "_" + k] == "True"
                    for k in ("valid", "fp", "hit", "early")
                }
                for k in ("error", "seconds", "at"):
                    x = row[name + "_" + k]
                    r[name][k] = float(x) if x else None
            rows.append(r)
    assert test.detail(rows) == json.loads((HERE / "Resultados.json").read_text())
    return rows


def run():
    test.verify()
    previous = first()
    src = ROOT / SECOND
    for k, v in json.loads((src / "intermedios79.json").read_text()).items():
        assert sha(ROOT / k) == v
    with patch.object(test, "EXAM", SECOND), patch.object(data, "EXAM", SECOND):
        data.prepare([SECOND])
        rows = test.predictions(SECOND)
    assert len(rows) == 1120 and len({r["seed"] for r in rows}) == 100
    assert sum(r["T"] is not None for r in rows) == 200
    assert sum((r["T"] or 0) >= 6 for r in rows) == 100
    combined = previous + rows
    assert len({r["key"] for r in combined}) == 3360
    assert len({r["seed"] for r in combined}) == 300
    test.save("BancoReplica.json", json.loads((src / "sello.json").read_text()))
    test.write(rows, "Replica.csv")
    test.save("Replica.json", test.detail(rows))
    test.save("Conjunto.json", test.detail(combined))


if __name__ == "__main__":
    torch.set_num_threads(2)
    run()
    from releer79 import verify_clips

    verify_clips(SECOND, "Replica.csv", "RelecturaReplica.json")
