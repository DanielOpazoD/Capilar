"""Comparación con 636 empleando intactas las reglas, semillas y métricas de 630.

Desde Research/Ciclos637 con entorno.sh cargado. Cada entrada de
cases[replica][condicion] contiene las filas y un diccionario de vectores
en segundos, con el lector "636" y los candidatos. NaN expresa abstención.
"""

from pathlib import Path

BASE = "636"
HISTORICAL = "629"
CONDITIONS = ("base", "tono", "deriva")


def _alias(name):
    # Intercambio reversible. También permite evaluar a 629 como candidato.
    return {BASE: HISTORICAL, HISTORICAL: BASE}.get(name, name)


def _by_reader(data):
    return {_alias(k): v for k, v in data.items()}


def swap_models(models):
    """Adaptar solo claves de lector y sufijos de las métricas de referencia."""
    for model in models.values():
        for cell in [model, *model["tramos"].values()]:
            for prefix in ("maeComun", "sesgoComun"):
                old, new = prefix + HISTORICAL, prefix + BASE
                if new in cell:
                    old, new = new, old
                if old in cell:
                    cell[new] = cell.pop(old)
    return _by_reader(models)


def swap_report(report):
    """Traducir en ambos sentidos sobre un informe propio, sin alterar etiquetas."""
    decision = report["decision"]
    decision["lector"] = _alias(decision["lector"])
    for key in ("balance", "elegibles", "cambioErrorComun", "vetos", "deltaU2IC95"):
        decision[key] = _by_reader(decision[key])
    for replica in report["replicas"].values():
        for camera in replica.values():
            camera["modelos"] = swap_models(camera["modelos"])
            camera["diferencias"] = _by_reader(camera["diferencias"])
            for origin, models in camera["origen"].items():
                camera["origen"][origin] = swap_models(models)
    return report


def evaluate(cases, repetitions=2000):
    from evaluar630 import evaluate as paired

    translated = {}
    for name, banks in cases.items():
        translated[name] = {}
        for camera, (rows, models) in banks.items():
            if BASE not in models or any(
                not isinstance(k, str) or not k.strip() for k in models
            ):
                raise ValueError("Se requieren lectores con nombre y la referencia 636")
            translated[name][camera] = (rows, _by_reader(models))
    return swap_report(paired(translated, repetitions=repetitions))


def save(cases, report, work, cycle=642):
    """Exportar el informe y los cuatro archivos auxiliares con referencia 636."""
    from evaluar630 import save as export

    if next(iter(report["decision"]["balance"])) != BASE:
        raise ValueError("La primera columna debe ser el lector 636")
    export(cases, report, work, cycle)
    # El exportador de 630 usa el orden de balance para los valores, pero
    # escribe un encabezado fijo en Cambios. Solo ese rótulo requiere adaptar.
    with (Path(work) / f"Cambios{cycle}.csv").open("r+b") as f:
        header = f.readline()
        before = f",cambio,{HISTORICAL},candidato".encode()
        after = f",cambio,{BASE},candidato".encode()
        if header.count(before) != 1 or len(before) != len(after):
            raise ValueError("Cambió la cabecera histórica de Cambios")
        f.seek(0)
        f.write(header.replace(before, after))
