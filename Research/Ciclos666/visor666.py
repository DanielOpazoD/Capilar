"""Ejemplo deliberado de confusión en una llegada lenta y su control."""

import csv
import json
import math
from pathlib import Path

import numpy as np

import compensacion666 as sim

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1] / "build/ciclos666"


def payload():
    with (WORK / "Pares666.csv").open() as f:
        rows = list(csv.DictReader(f))
    with (HERE / "Estres666.csv").open() as f:
        totals = {
            float(r["lambda"]): int(r["fpMixta"])
            for r in csv.DictReader(f)
            if r["motor"] == "total" and r["T90_del_par_s"] == "total"
        }
    seed = 14600013
    engine = "590"
    shift = np.random.default_rng([666, seed]).random() < 0.33
    scenes = sim.MOTORS[engine].family(seed, shift)
    t, base, branches = sim.scenarios(engine, seed)

    def trace(z):
        return np.round(z[0][20:, :13, 0].astype(float).mean(1), 6).tolist()

    cases = []
    for k in sorted(branches, reverse=True):
        (row,) = [
            r for r in rows if int(r["semilla"]) == seed and float(r["lambda"]) == k
        ]
        target = float(row["mixta"])
        assert row["motor"] == engine and float(row["T90"]) == t
        cases.append(
            {
                "factor": k,
                "fp": totals[k],
                "control": target if math.isfinite(target) else None,
                "obs": trace(branches[k][0]),
            }
        )
    assert cases[-1]["obs"] == trace(base)
    return {
        "truth": t,
        "t": float(row["llega"]),
        "obs": trace(base),
        "full": (100 * scenes[0][2]).tolist(),
        "partial": (100 * scenes[6][2]).tolist(),
        "cases": cases,
    }


if __name__ == "__main__":
    html = (HERE / "plantilla666.html.in").read_text()
    data = json.dumps(payload(), allow_nan=False, separators=(",", ":"))
    (WORK / "Capilar666.html").write_text(html.replace("/*EXPERIMENTO*/", data))
