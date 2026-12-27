"""Comparar opciones fijadas antes de los exámenes. Incluye controles del extractor Swift."""

import csv
import json
import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import torch
from evaluar612 import verify
from evaluar618 import measures

import decision663 as engine
from banco660 import CAMERAS, EXAM, WORK, cached, rows
from evaluar664 import BASE, evaluate, rank, save
from fusion662 import load_observations
from swift664 import NAME
from tomar663 import read


def read_signals(bank):
    data = rows(bank)
    readings = engine.candidates(*cached(bank), *load_observations(bank))
    if tuple(readings) != engine.MODES:
        raise ValueError("Orden de lectores inesperado")
    reference = np.load(WORK / f"{bank}_657P.npy", allow_pickle=False)
    np.testing.assert_allclose(readings[BASE], reference, atol=2e-6, rtol=1e-7)
    return data, readings


def read_individual(z, q, pos, *, stage=664):
    if torch.get_num_threads() != 1:
        torch.set_num_threads(1)
    if stage not in (664, 665):
        raise ValueError("Etapa desconocida")
    _, out = read(z, q, pos, BASE)
    return out


def swift_metrics(stage):
    if stage not in (664, 665):
        raise ValueError("Prueba de transferencia desconocida")
    return WORK / f"MetricasSwift{stage}.json"


def swift_checks(stage=664):
    """Las decisiones se calculan en CPU sin la información de la escena."""
    torch.set_num_threads(1)
    with np.load(WORK / NAME / "raw00000.npz", allow_pickle=False) as source:
        obs = [source[k] for k in ("z", "q", "pos")]
    workers = max(1, int(os.getenv("CAPILAR_PROCESOS", "6")))
    if workers == 1:
        results = [
            read_individual(*args, stage=stage) for args in zip(*obs, strict=True)
        ]
    else:
        with ProcessPoolExecutor(workers) as pool:
            results = list(pool.map(read_individual, *obs, chunksize=20))
    meta = json.loads((WORK / f"{NAME}.json").read_bytes())
    if not isinstance(meta, list) or len(meta) != len(results):
        raise ValueError("Faltan referencias de la extracción Swift")
    readings = {k: np.array([d[k] for d in results]) for k in engine.MODES}
    data = {}
    for key, t in readings.items():
        verify(meta, t)
        data[key] = measures(meta, t, readings[BASE], BASE)
    with (WORK / f"PrediccionesSwift{stage}.csv").open("w", newline="") as dst:
        writer = csv.writer(dst, lineterminator="\n")
        writer.writerow(
            ["perfil", "id", "variante", "caso", "fallo", "T90", "tardio", *readings]
        )
        for r, d in zip(meta, results, strict=True):
            writer.writerow(
                [
                    r["grupo"],
                    r["id"],
                    r["variante"],
                    r["caso"],
                    r.get("fallo"),
                    r["verdad"],
                    r.get("tardio"),
                    *(v if np.isfinite(v) else None for v in d.values()),
                ]
            )
    swift_metrics(stage).write_text(
        json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    )
    return data


def apply_swift_veto(report, data):
    decision = report["decision"]
    decision["previoSwift"] = decision["lector"]
    if set(data) != set(decision["balance"]):
        raise ValueError("Faltan lectores en el ensayo de transferencia")
    for key, v in data.items():
        errors = [k for k in ("fpNuevo", "anticipaNueva") if v[k]]
        if errors:
            decision["vetos"][key].append(
                {"replica": NAME, "condicion": "swift", "motivos": errors}
            )
            decision["elegibles"][key] = False
    decision["lector"] = next(iter(rank(decision)), BASE)
    report["swift"] = data


def batch(banks):
    banks = list(banks)
    keys = [p + k for p in banks for k in CAMERAS]
    workers = min(max(1, int(os.getenv("CAPILAR_PROCESOS", "6"))), len(keys))
    with ProcessPoolExecutor(workers) as pool:
        result = dict(zip(keys, pool.map(read_signals, keys), strict=True))
    return {p: {k: result[p + k] for k in CAMERAS} for p in banks}


def run():
    data = swift_checks()
    cases = batch(EXAM)
    report = evaluate(cases)
    apply_swift_veto(report, data)
    save(cases, report, WORK, cycle=664)
    print(json.dumps(report["decision"], indent=2, ensure_ascii=False))


if __name__ == "__main__":
    run()
