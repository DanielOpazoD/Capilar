"""Mediciones individuales y trazabilidad del cambio respecto de 636."""

import csv
import json

import numpy as np
import torch
from seguimiento635 import describe

from banco637 import CAMERAS, EXAM, WORK, blocks
from ensayo642 import BASE, read_individual


def compare(bank, chunk, model):
    reference = np.array([float(v[BASE] or "nan") for v in chunk])
    current = np.array([float(v[model] or "nan") for v in chunk])
    changed = np.isfinite(reference) != np.isfinite(current)
    audit = changed.copy()
    for flag in (False, True):
        ix = np.flatnonzero((np.isfinite(current) == flag) & (~changed))
        if len(ix):
            audit[ix[0]] = True
    start = 0
    delta = 0.0
    for values in blocks(bank):
        n = len(values[0])
        for i in np.flatnonzero(audit[start : start + n]):
            vector = read_individual(*(v[i] for v in values))
            for key, arr in [(model, current), (BASE, reference)]:
                t = vector[key]
                ref = arr[start + i]
                if np.isnan(t) != np.isnan(ref):
                    raise ValueError(f"Respuesta distinta en {bank}, {start + i}")
                if np.isfinite(ref):
                    delta = max(delta, abs(t - ref))
        start += n
    if start != len(chunk) or delta > 0.0002:
        raise ValueError("Diferencia entre cálculo individual y lote")
    return {
        "n": int(audit.sum()),
        "cambios": int(changed.sum()),
        "difMax": float(delta),
    }


def run():
    torch.set_num_threads(1)
    decision = json.loads((WORK / "Decision642.json").read_bytes())
    chosen = decision["lector"]
    with (WORK / "Predicciones642.csv").open() as f:
        data = list(csv.DictReader(f))
    grouped = {c: [v for v in data if v["condicion"] == c] for c in CAMERAS}
    names = (BASE, chosen) if chosen != BASE else (BASE,)
    report = describe(grouped, names)
    checks = {}
    for c, chunk in grouped.items():
        for p in EXAM:
            bank = p + c
            checks[bank] = compare(
                bank, [v for v in chunk if v["replica"] == p], chosen
            )
            print(bank, checks[bank], flush=True)
    report["lecturasCPU"] = checks
    (WORK / "Seguimiento642.json").write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    run()
