"""Reglas de selección de 658 frente a 657P y auditoría pareada de controles."""

import csv
from pathlib import Path

BASE = "657P"
PREVIOUS = "648S"


def _alias(k):
    return {BASE: PREVIOUS, PREVIOUS: BASE}.get(k, k)


def _readers(mapping):
    return {_alias(k): v for k, v in mapping.items()}


def swap_models(models):
    """Adaptar los sufijos del error común sin cambiar las cifras."""
    for model in models.values():
        for cell in [model, *model["tramos"].values()]:
            for prefix in ("maeComun", "sesgoComun"):
                old, new = prefix + PREVIOUS, prefix + BASE
                if new in cell:
                    old, new = new, old
                if old in cell:
                    cell[new] = cell.pop(old)
    return _readers(models)


def swap_report(report):
    """Cambiar en ambas direcciones entre los esquemas de 658 y 664."""
    decision = report["decision"]
    decision["lector"] = _alias(decision["lector"])
    for key in (
        "balance",
        "elegibles",
        "cambioErrorComun",
        "vetos",
        "deltaU2IC95",
        "balanceGeneral",
        "deltaCifrasGeneral",
        "deltaAciertosGeneral",
        "deltaU2GeneralIC95",
        "familiasGeneral",
    ):
        decision[key] = _readers(decision[key])
    for banks in report["replicas"].values():
        for bank in banks.values():
            bank["modelos"] = swap_models(bank["modelos"])
            bank["diferencias"] = _readers(bank["diferencias"])
            for origin, models in bank["origen"].items():
                bank["origen"][origin] = swap_models(models)
    for origins in report["familias"].values():
        for segments in origins.values():
            for segment, models in segments.items():
                segments[segment] = _readers(models)
    return report


def rank(decision):
    """Mismo orden de 658, sin incluir la referencia."""
    from evaluar658 import rank as previous_rank

    table = {
        k: _readers(decision[k]) for k in ("balance", "elegibles", "cambioErrorComun")
    }
    return [_alias(k) for k in previous_rank(table)]


def evaluate(cases, repetitions=2000):
    from evaluar658 import evaluate as previous

    from causas664 import audit

    translated = {}
    for rep, banks in cases.items():
        translated[rep] = {}
        for camera, (rows, models) in banks.items():
            if BASE not in models:
                raise ValueError("Falta la referencia 657P")
            translated[rep][camera] = rows, _readers(models)
    report = swap_report(previous(translated, repetitions))
    # La auditoría por causa queda fuera del cálculo del balance y sus vetos.
    report["causas"] = audit(cases, report, BASE)
    return report


def save(cases, report, work, cycle=664):
    from evaluar630 import BASE as historical
    from evaluar630 import save as export

    from causas664 import write

    if next(iter(report["decision"]["balance"])) != BASE:
        raise ValueError("La referencia debe ser 657P")
    export(cases, report, work, cycle)
    root = Path(work)
    with (root / f"Cambios{cycle}.csv").open("r+b") as f:
        header = f.readline()
        old = f",cambio,{historical},candidato".encode()
        if header.count(old) != 1:
            raise ValueError("Cabecera de Cambios incompatible")
        body = f.read()
        f.seek(0)
        f.write(header.replace(old, f",cambio,{BASE},candidato".encode()))
        f.write(body)
        f.truncate()
    with (root / f"Familias{cycle}.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        keys = list(report["decision"]["familiasGeneral"][BASE])
        writer.writerow(["replica", "origen", "tramo", "lector", *keys])
        for rep, origins in report["familias"].items():
            for origin, segments in origins.items():
                for segment, models in segments.items():
                    for m, stats in models.items():
                        writer.writerow(
                            [rep, origin, segment, m, *(stats[k] for k in keys)]
                        )
    write(report["causas"], root / f"Causas{cycle}.csv")
