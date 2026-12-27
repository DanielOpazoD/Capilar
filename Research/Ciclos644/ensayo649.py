"""Comparar opciones fijadas antes de los exámenes. Incluye controles del extractor Swift."""

import csv
import json

import decision648
import inferir631
import inferir638
import lector627
import numpy as np
import torch
from evaluar612 import verify
from evaluar618 import measures

import inferir645
from banco644 import CAMERAS, EXAM, WORK, cached, rows
from evaluar649 import BASE, evaluate, rank, save
from fusion647 import load_observations
from huella647 import spatial
from swift649 import NAME


def read_signals(bank):
    data = rows(bank)
    readings = decision648.candidates(*cached(bank), *load_observations(bank))
    if tuple(readings) != decision648.MODES:
        raise ValueError("Orden de lectores inesperado")
    reference = np.load(WORK / f"{bank}_641S.npy", allow_pickle=False)
    np.testing.assert_allclose(readings[BASE], reference, atol=2e-6, rtol=1e-7)
    return data, readings


def read_individual(z, q, pos):
    if torch.get_num_threads() != 1:
        torch.set_num_threads(1)
    out = {k: np.nan for k in decision648.MODES}

    def decide(a, f, args, parts, mode):
        g, _ = inferir631.predict(*args)
        h, _ = inferir638.predict(*args)
        k, parts = inferir645.predict(*args)
        results = decision648.candidates(a, f, g, h, k, spatial(args[0]))
        for name, value in results.items():
            out[name] = float(value[0])
        return out[mode], parts, {}

    lector627.process(z, q, pos, BASE, decide)
    return out


def swift_checks():
    """Las decisiones se calculan en CPU sin la información de la escena."""
    torch.set_num_threads(1)
    with np.load(WORK / NAME / "raw00000.npz", allow_pickle=False) as source:
        obs = [source[k] for k in ("z", "q", "pos")]
    results = [read_individual(*args) for args in zip(*obs, strict=True)]
    meta = json.loads((WORK / f"{NAME}.json").read_bytes())
    readings = {k: np.array([d[k] for d in results]) for k in decision648.MODES}
    data = {}
    for key, t in readings.items():
        verify(meta, t)
        data[key] = measures(meta, t, readings[BASE], BASE)
    with (WORK / "PrediccionesSwift649.csv").open("w", newline="") as dst:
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
    (WORK / "Swift649.json").write_text(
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


def run():
    cases = {p: {k: read_signals(p + k) for k in CAMERAS} for p in EXAM}
    report = evaluate(cases)
    apply_swift_veto(report, swift_checks())
    save(cases, report, WORK, cycle=649)
    print(json.dumps(report["decision"], indent=2, ensure_ascii=False))


if __name__ == "__main__":
    run()
