"""Comparación de cada familia bajo las tres exposiciones. Solo tras la evaluación."""

import csv
import json
from collections import Counter
from pathlib import Path

import numpy as np

from banco630 import CAMERAS, WORK

MODELS = ("629", "633A")


def describe(series, models=MODELS):
    rows = series["base"]
    for c in CAMERAS:
        if [r["id"] for r in rows] != [r["id"] for r in series[c]]:
            raise ValueError("Se perdió el emparejamiento")
    t = np.array([float(r["T90"] or 0) for r in rows])
    true = t > 0
    trials = {}
    seen = []
    for name in models:
        d = np.array([[float(r[name] or np.nan) for r in series[c]] for c in CAMERAS])
        seen.append(d)
        trials[name] = {
            "llegadas": int(true.sum()),
            "siempreConCifra": int((np.isfinite(d).all(0) & true).sum()),
            "siempreAcertadas": int(((abs(d - t) < 0.5).all(0) & true).sum()),
            "sinNingunaCifra": int((~np.isfinite(d).any(0) & true).sum()),
        }
        for j, c in enumerate(CAMERAS):
            z = d[j]
            issued = np.isfinite(z)
            gain = issued & true & ~np.isfinite(seen[0][j])
            loss = ~issued & true & np.isfinite(seen[0][j])
            fp = Counter(
                r["caso"]
                for i, r in enumerate(rows)
                if not true[i] and issued[i] and r["caso"] != "pendiente"
            )
            trials[name][c] = {
                "fp": fp,
                "altas": int(gain.sum()),
                "bajas": int(loss.sum()),
                "aciertosRetirados": int((loss & (abs(seen[0][j] - t) < 0.5)).sum()),
                "aciertosNuevas": int((gain & (abs(z - t) < 0.5)).sum()),
                "maeNuevas": float(abs(z[gain] - t[gain]).mean())
                if gain.any()
                else None,
                "altasPorOrigen": Counter(rows[i]["origen"] for i in np.where(gain)[0]),
            }
    common = true & np.isfinite(seen).all((0, 1))
    trials["comunesEnLasTres"] = int(common.sum())
    for name, d in zip(models, seen, strict=True):
        trials[name]["rangoMedioComun"] = (
            float(np.ptp(d[:, common], axis=0).mean()) if common.any() else None
        )
    return trials


def run(work=WORK):
    results = {}
    for part, key in (("", "seleccion"), ("Confirmacion", "confirmacion")):
        with (Path(work) / f"Predicciones{part}635.csv").open() as f:
            records = list(csv.DictReader(f))
        results[key] = describe(
            {c: [r for r in records if r["condicion"] == c] for c in CAMERAS}
        )
    (Path(work) / "Seguimiento635.json").write_text(
        json.dumps(results, indent=2, allow_nan=False, ensure_ascii=False) + "\n"
    )


if __name__ == "__main__":
    run()
