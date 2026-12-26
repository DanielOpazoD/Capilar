"""Comparar reglas cerradas. Cada réplica mantiene las tres exposiciones juntas."""

import argparse
import json

import numpy as np

from banco630 import CAMERAS, WORK
from decision633 import candidates
from evaluar630 import evaluate, save
from inferir631 import FOLLOWUP, TEST, cached, inputs


def condition(bank):
    rows = json.loads((inputs(bank) / f"{bank}.json").read_bytes())
    readings = candidates(*cached(bank))
    ref = readings["629"]
    if inputs(bank) == WORK:
        np.testing.assert_allclose(
            np.load(WORK / f"{bank}_629.npy"), ref, atol=2e-6, rtol=1e-6
        )
    np.testing.assert_array_equal(np.isfinite(readings["632T"]), np.isfinite(ref))
    return rows, readings


def previous():
    """Regresión en bancos conocidos para identificar alarmas antes del examen."""
    audit = {}
    for bank in TEST + FOLLOWUP:
        rows, readings = condition(bank)
        y = np.array([r["verdad"] or 0.0 for r in rows])
        take = np.isfinite(readings["629"])
        audit[bank] = {}
        for name, t in readings.items():
            measured = np.isfinite(t)
            valid = measured & (y > 0)
            negatives = np.where((y == 0) & measured & ~take)[0]
            audit[bank][name] = {
                "adicionalesSinCruceHasta8": [rows[i]["id"] for i in negatives],
                "cifras": int(valid.sum()),
                "aciertos": int((valid & (abs(t - y) < 0.5)).sum()),
                "mae": float(np.mean(abs(t[valid] - y[valid])))
                if valid.any()
                else None,
            }
    (WORK / "Historicos633.json").write_text(
        json.dumps(audit, indent=2, allow_nan=False) + "\n"
    )


def run(exam=False, repetitions=2000):
    splits = ("e630", "f630") if exam else ("d630",)
    cases = {p: {k: condition(p + k) for k in CAMERAS} for p in splits}
    report = evaluate(cases, repetitions=repetitions)
    save(cases, report, WORK, cycle=635 if exam else 633)
    print(json.dumps(report["decision"], indent=2, ensure_ascii=False))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--examen", action="store_true")
    args = cli.parse_args()
    if not args.examen:
        previous()
    run(args.examen)
