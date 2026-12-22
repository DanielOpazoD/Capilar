"""Diagnóstico de las pérdidas de contraste base. No cambia el lector ni las fechas."""

import json
from collections import Counter

import numpy as np
from evaluar299 import DEST, inputs_for
from regla250 import allowed, measures
from rutas282 import read
from sello298 import ROOT, verify


def reasons(a):
    p = a["optical"]
    stats = measures(a)
    gates = {
        "veto": ~a["veto"],
        "disponible": a["available"],
        "menor8": a["t"] < 8,
        "respaldo": p[:, 0] > 6,
        "registro": p[:, 7] > 0.8,
        "soporte": p[:, 8] > 0.1,
        "margen": p[:, 5] > -1.5,
        "ancho": a["width"] < 0.85,
        "acuerdo": abs(a["post"][:, 1] - a["t"]) < 0.4,
        "oldlow": a["oldlow"] > 0.88,
        "detencion": a["stop"] < 0.16,
        "low": a["low"] > 0.55,
        "dispersion": stats[:, 4] < 0.065,
    }
    assert np.array_equal(
        np.logical_and.reduce(list(gates.values())) & ~a["admitted"], allowed(a, stats)
    )
    gates.update(tardio=a["late"] > 0.8, inicio=a["t"] >= 5.85)
    return gates


def audit():
    verify()
    groups = {}
    for case in ["recuperacion", "control"]:
        hits = Counter()
        single = Counter()
        via = Counter()
        total = Counter()
        for name in ["examen", "confirmacion"]:
            a, _, file = inputs_for(name)
            checks = reasons(a)
            rows = read(DEST / f"{name}.json")
            for record, r in zip(read(file.with_suffix(".json")), rows, strict=True):
                if r["contrast"] != 1 or (r["T"] is None) != (case == "control"):
                    continue
                assert record["key"] == r["key"]
                via.update([r["via"]])
                if r["via"] == "otros controles":
                    i = record["index"]
                    failed = sorted(k for k, passed in checks.items() if not passed[i])
                    assert failed
                    hits.update(failed)
                    total.update([len(failed)])
                    if len(failed) == 1:
                        single.update(failed)
        groups[case] = {
            "via": dict(via),
            "overlapping": dict(hits.most_common()),
            "single": dict(single.most_common()),
            "counts": dict(total),
        }
    (ROOT / "Rechazo299.json").write_text(
        json.dumps(groups, ensure_ascii=False, indent=2) + "\n"
    )
    print(groups)


if __name__ == "__main__":
    audit()
