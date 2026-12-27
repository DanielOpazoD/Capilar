"""Describe las opciones en los dos bancos empleados para diseñar las reglas."""

import json

import numpy as np

from banco637 import CAMERAS, WORK, cached, rows
from decision641 import candidates


def summarize(bank):
    with np.load(WORK / f"{bank}_638.npz") as states:
        scores = candidates(*cached(bank), dict(states))
    data = rows(bank)
    t90 = np.array([r["verdad"] or 0 for r in data])
    positive = t90 > 0
    later = np.array([r["caso"] == "pendiente" for r in data])
    before = np.isfinite(scores["636"])
    report = {}
    for key, x in scores.items():
        now = np.isfinite(x)
        correct = now & (np.abs(t90 - x) < 0.5) & positive
        report[key] = {
            "cifras": int((now & positive).sum()),
            "aciertos": int(correct.sum()),
            "nuevas": int((now & positive & ~before).sum()),
            "perdidas": int((before & positive & ~now).sum()),
            "fp": int((now & ~positive & ~later).sum()),
            "fpNuevos": int((now & ~positive & ~before & ~later).sum()),
            "anticipa": int((now & later).sum()),
            "anticipaNuevas": int((now & later & ~before).sum()),
            "mae": float(abs(t90 - x)[positive & now].mean()),
        }
    return report


if __name__ == "__main__":
    table = {s + c: summarize(s + c) for s in ("k636", "d630") for c in CAMERAS}
    (WORK / "Desarrollo641.json").write_text(
        json.dumps(table, indent=2, allow_nan=False) + "\n"
    )
    for name in next(iter(table.values())):
        print(
            name,
            {
                k: sum(r[name][k] for r in table.values())
                for k in table["k636base"][name]
                if k != "mae"
            },
        )
