"""Comparación contra 648S con la selección y los vetos de 649.

Cada familia tiene una única llegada y tres versiones de cámara. Los estados
por familia describen la cobertura en esas tres tomas emparejadas. Nunca
intervienen en la elección del lector ni autorizan elegir una cámara a posteriori.
"""

import csv
from pathlib import Path

BASE = "648S"
PREVIOUS = "641S"
CONDITIONS = ("base", "tono", "deriva")


def _alias(name):
    return {BASE: PREVIOUS, PREVIOUS: BASE}.get(name, name)


def _readers(data):
    return {_alias(name): value for name, value in data.items()}


def swap_models(models):
    """Intercambio reversible del nombre y los sufijos de la referencia."""
    for model in models.values():
        for entry in [model, *model["tramos"].values()]:
            for key in ("maeComun", "sesgoComun"):
                old, new = key + PREVIOUS, key + BASE
                if new in entry:
                    old, new = new, old
                if old in entry:
                    entry[new] = entry.pop(old)
    return _readers(models)


def swap_report(report):
    """Convertir los campos del formato 649 en una copia propia del informe."""
    d = report["decision"]
    d["lector"] = _alias(d["lector"])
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
    ):
        d[key] = _readers(d[key])
    for banks in report["replicas"].values():
        for bank in banks.values():
            bank["modelos"] = swap_models(bank["modelos"])
            bank["diferencias"] = _readers(bank["diferencias"])
            for origin, models in bank["origen"].items():
                bank["origen"][origin] = swap_models(models)
    return report


def rank(decision):
    """Mismo orden que 649, excluyendo al lector de referencia."""
    from evaluar649 import rank as previous_rank

    table = {
        k: _readers(decision[k]) for k in ("balance", "elegibles", "cambioErrorComun")
    }
    return [_alias(k) for k in previous_rank(table)]


def _summarize(before, current, subset):
    n0, h0 = before[:, subset]
    n, h = current[:, subset]
    unread = n0 == 0
    rescued = unread & (h > 0)
    return {
        "n": int(subset.sum()),
        "tomasConCifra": int(n.sum()),
        "tomasConAcierto": int(h.sum()),
        "conCifra": int((n > 0).sum()),
        "conAcierto": int((h > 0).sum()),
        "cifraEnDosOMas": int((n >= 2).sum()),
        "aciertoEnDosOMas": int((h >= 2).sum()),
        "cifraEnTres": int((n == 3).sum()),
        "aciertoEnTres": int((h == 3).sum()),
        "sinCifraAntes": int(unread.sum()),
        "gananCifra": int((unread & (n > 0)).sum()),
        "pierdenCifra": int(((n0 > 0) & (n == 0)).sum()),
        "gananAcierto": int(((h0 == 0) & (h > 0)).sum()),
        "pierdenAcierto": int(((h0 > 0) & (h == 0)).sum()),
        "recuperadasConAcierto": int(rescued.sum()),
        "recuperadasConErrorTambien": int((rescued & (n > h)).sum()),
        "recuperadasConTresAciertos": int((rescued & (h == 3)).sum()),
        "nuevasSinAcierto": int((unread & (n > 0) & (h == 0)).sum()),
    }


def _families(cases, names):
    import numpy as np
    from evaluar612 import RANGES

    # 649 ya exigió las mismas filas y etiquetas en las tres cámaras,
    # una llegada por familia y familias disjuntas entre réplicas.
    output = {}
    for rep, banks in cases.items():
        rows = banks["base"][0]
        ix = [i for i, r in enumerate(rows) if r["caso"] == "llega"]
        y = np.array([rows[i]["verdad"] for i in ix])
        group = np.array([rows[i].get("origen", rows[i].get("serie", "")) for i in ix])
        if rep == "total" or "total" in group:
            raise ValueError("El nombre total está reservado para las agrupaciones")
        counts = {}
        for name in names:
            values = np.stack(
                [np.asarray(banks[c][1][name], float)[ix] for c in CONDITIONS]
            )
            counts[name] = np.stack(
                (np.isfinite(values).sum(0), (np.abs(values - y) < 0.5).sum(0))
            )
        output[rep] = {}
        for origin in ["total", *sorted(set(group.tolist()))]:
            valid = (group == origin) if origin != "total" else (y > 0)
            output[rep][origin] = {}
            for segment, (lo, hi) in RANGES.items():
                subset = valid & (y >= lo) & (y < hi)
                output[rep][origin][segment] = {
                    m: _summarize(counts[BASE], counts[m], subset) for m in names
                }

    total = {}
    for replica in output.values():
        for origin, segments in replica.items():
            for segment, models in segments.items():
                by_name = total.setdefault(origin, {}).setdefault(segment, {})
                for m, stats in models.items():
                    aggregate = by_name.setdefault(m, {})
                    for k, value in stats.items():
                        aggregate[k] = aggregate.get(k, 0) + value
    return {"total": total, **output}


def evaluate(cases, repetitions=2000):
    from evaluar649 import evaluate as previous

    translated = {}
    for rep, banks in cases.items():
        translated[rep] = {}
        for camera, (rows, models) in banks.items():
            if BASE not in models:
                raise ValueError("Falta la referencia 648S")
            translated[rep][camera] = rows, _readers(models)
    report = swap_report(previous(translated, repetitions))
    report["familias"] = _families(cases, report["decision"]["balance"])
    report["decision"]["familiasGeneral"] = report["familias"]["total"]["general"][
        "todas"
    ]
    return report


def save(cases, report, work, cycle=658):
    """Archivos de 649 y Familias{ciclo}.csv por réplica, grupo y duración."""
    from evaluar630 import BASE as historical
    from evaluar630 import save as export

    if next(iter(report["decision"]["balance"])) != BASE:
        raise ValueError("La referencia debe ser 648S")
    export(cases, report, work, cycle)
    root = Path(work)
    # La única columna fija en el exportador histórico está en Cambios.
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
    with (root / f"Familias{cycle}.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        keys = list(report["decision"]["familiasGeneral"][BASE])
        writer.writerow(["replica", "origen", "tramo", "lector", *keys])
        for rep, by_origin in report["familias"].items():
            for origin, segments in by_origin.items():
                for segment, models in segments.items():
                    for m, stats in models.items():
                        writer.writerow(
                            [rep, origin, segment, m, *(stats[k] for k in keys)]
                        )
