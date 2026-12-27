"""Mediciones individuales y trazabilidad del cambio respecto de 641S."""

import argparse
import csv
import json

import numpy as np
import torch
from seguimiento635 import describe

from banco644 import CAMERAS, CONFIRM, EXAM, WORK, blocks
from ensayo649 import BASE, read_individual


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
        raise ValueError(
            f"Relectura distinta en {bank}, {start} de {len(chunk)} filas, error máximo {delta} s"
        )
    return {
        "n": int(audit.sum()),
        "cambios": int(changed.sum()),
        "difMax": float(delta),
    }


def run(cycle=649):
    torch.set_num_threads(1)
    stage = "Adopcion650" if cycle == 650 else "Decision649"
    decision = json.loads((WORK / f"{stage}.json").read_bytes())
    chosen = decision["lector"]
    with (WORK / f"Predicciones{cycle}.csv").open() as f:
        data = list(csv.DictReader(f))
    grouped = {c: [v for v in data if v["condicion"] == c] for c in CAMERAS}
    names = (BASE, chosen) if chosen != BASE else (BASE,)
    report = describe(grouped, names)
    # Conservar las cifras originales del ensayo y sus diferencias numéricas
    # en Comprobacion*.json. Auditar el resultado individual con otro pase
    # también individual, manteniendo el límite original de 0,2 ms.
    assurance = json.loads((WORK / f"Comprobacion{cycle}.json").read_bytes())
    if not assurance["igualSeleccionYVetos"]:
        raise ValueError("Selección no reproducida en CPU")
    with (WORK / "individual" / f"Predicciones{cycle}.csv").open() as f:
        individual = list(csv.DictReader(f))
    for a, b in zip(data, individual, strict=True):
        if any(a[k] != b[k] for k in ("replica", "id", "condicion", "caso")):
            raise ValueError("Se modificó el orden de las tomas")
    grouped_cpu = {c: [v for v in individual if v["condicion"] == c] for c in CAMERAS}
    report["relectura"] = describe(grouped_cpu, names)
    checks = {}
    for c, chunk in grouped_cpu.items():
        for p in CONFIRM if cycle == 650 else EXAM:
            bank = p + c
            checks[bank] = compare(
                bank, [v for v in chunk if v["replica"] == p], chosen
            )
            print(bank, checks[bank], flush=True)
    report["repeticionCPU"] = checks
    (WORK / f"Seguimiento{cycle}.json").write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--ciclo", type=int, choices=(649, 650), default=649)
    run(parser.parse_args().ciclo)
