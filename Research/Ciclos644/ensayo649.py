"""Comparar opciones fijadas antes de los exámenes. Incluye controles del extractor Swift."""

import csv
import json

import inferir631
import inferir638
import lector627
import numpy as np
import torch
from evaluar612 import verify
from evaluar618 import measures

import decision648
import decision651
import inferir645
from banco644 import CAMERAS, EXAM, WORK, cached, rows
from evaluar649 import BASE, evaluate, rank, save
from fusion647 import load_observations
from huella647 import spatial
from swift649 import NAME


def stage_for(bank):
    if bank[:4] in ("e651", "f651", "g652", "h652"):
        import banco651

        if bank[:4] not in banco651.EXTRA:
            raise ValueError("Réplica inválida")
        return 651
    return 649


def rule(stage):
    return {649: decision648, 651: decision651}[stage]


def read_signals(bank):
    engine = rule(stage_for(bank))
    data = rows(bank)
    readings = engine.candidates(*cached(bank), *load_observations(bank))
    if tuple(readings) != engine.MODES:
        raise ValueError("Orden de lectores inesperado")
    reference = np.load(WORK / f"{bank}_641S.npy", allow_pickle=False)
    np.testing.assert_allclose(readings[BASE], reference, atol=2e-6, rtol=1e-7)
    return data, readings


def read_individual(z, q, pos, *, stage=649):
    engine = rule(stage)
    if torch.get_num_threads() != 1:
        torch.set_num_threads(1)
    out = {k: np.nan for k in engine.MODES}

    def decide(a, f, args, parts, mode):
        g, _ = inferir631.predict(*args)
        h, _ = inferir638.predict(*args)
        k, parts = inferir645.predict(*args)
        results = engine.candidates(a, f, g, h, k, spatial(args[0]))
        for name, value in results.items():
            out[name] = float(value[0])
        return out[mode], parts, {}

    lector627.process(z, q, pos, BASE, decide)
    return out


def swift_metrics(stage):
    if stage not in (649, 651):
        raise ValueError("Prueba de transferencia desconocida")
    return WORK / f"MetricasSwift{stage}.json"


def swift_checks(stage=649):
    """Las decisiones se calculan en CPU sin la información de la escena."""
    engine = rule(stage)
    torch.set_num_threads(1)
    with np.load(WORK / NAME / "raw00000.npz", allow_pickle=False) as source:
        obs = [source[k] for k in ("z", "q", "pos")]
    results = [read_individual(*args, stage=stage) for args in zip(*obs, strict=True)]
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


def run(stage=649):
    selection = EXAM
    if stage == 651:
        from banco651 import EXAM as selection
        from validar651 import veto
    cases = {p: {k: read_signals(p + k) for k in CAMERAS} for p in selection}
    report = evaluate(cases)
    apply_swift_veto(report, swift_checks(stage))
    if stage == 651:
        veto(report)
    save(cases, report, WORK, cycle=stage)
    print(json.dumps(report["decision"], indent=2, ensure_ascii=False))


if __name__ == "__main__":
    run()
