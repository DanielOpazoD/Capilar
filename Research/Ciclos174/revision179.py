"""Errores, controles y ventanas solapadas en la evaluación congelada."""

import numpy as np
from datos174 import ROOT, read, write
from metricas179 import summary


def audit():
    rows = read(ROOT / "Lecturas.json")
    twin = [r for r in rows if r["seed"] == 8600049 and r["slot"] in (0, 1)]
    assert len(twin) == 2
    assert all(twin[0][k] == twin[1][k] for k in ["178", "prob", "range90", "reason"])
    result = dict(twins=twin)
    result["groups"] = {
        k: summary([r for r in rows if r["reason"] == k], "178")
        for k in sorted({r["reason"] for r in rows})
    }
    subset = [r for r in rows if r["178"] and r["T"] is not None]
    tr = np.array(
        [[r["178"]["onset"] - r["start"], r["178"]["t90"] - r["T"]] for r in subset]
    )
    result["onset"] = float(abs(tr[:, 0]).mean())
    result["endpoint"] = float(abs(tr.sum(1)).mean())
    result["duration"] = float(abs(tr[:, 1]).mean())
    result["failures"] = [
        r
        for r in rows
        if r["178"] and (r["T"] is None or abs(r["T"] - r["178"]["t90"]) >= 0.5)
    ]
    result["interval"] = dict(
        above=sum(r["range90"][0] > r["T"] for r in subset),
        below=sum(r["range90"][1] < r["T"] for r in subset),
    )
    return result


if __name__ == "__main__":
    write(ROOT / "Revision179.json", audit())
