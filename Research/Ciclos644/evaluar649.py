"""Comparar con 641S y exigir progreso en el grupo general.

Activar entorno.sh. cases[replica][condicion] contiene filas y predicciones
por lector, en segundos con NaN para abstención. Se conserva el orden de 642
entre quienes superan también los requisitos del grupo general.
"""

from pathlib import Path

BASE = "641S"
PREVIOUS = "636"
CONDITIONS = ("base", "tono", "deriva")
EPS = 1e-12


def _swap(name):
    return {BASE: PREVIOUS, PREVIOUS: BASE}.get(name, name)


def _readers(mapping):
    return {_swap(k): v for k, v in mapping.items()}


def swap_models(models):
    """Adaptar solo las claves que dependen del nombre de la referencia."""
    for m in models.values():
        for cell in [m, *m["tramos"].values()]:
            for k in ("maeComun", "sesgoComun"):
                old, new = k + PREVIOUS, k + BASE
                if new in cell:
                    old, new = new, old
                if old in cell:
                    cell[new] = cell.pop(old)
    return _readers(models)


def swap_report(report):
    """Conversión reversible de las métricas de 642 en una copia propia."""
    d = report["decision"]
    d["lector"] = _swap(d["lector"])
    for key in ("balance", "elegibles", "cambioErrorComun", "vetos", "deltaU2IC95"):
        d[key] = _readers(d[key])
    for replica in report["replicas"].values():
        for bank in replica.values():
            bank["modelos"] = swap_models(bank["modelos"])
            bank["diferencias"] = _readers(bank["diferencias"])
            for origin, models in bank["origen"].items():
                bank["origen"][origin] = swap_models(models)
    return report


def rank(decision):
    """Candidatos que superan la base, ordenados por U2 y luego error común."""
    score = decision["balance"]
    error = decision["cambioErrorComun"]
    return sorted(
        [m for m in score if decision["elegibles"][m] and score[m] > score[BASE] + EPS],
        key=lambda m: (-score[m], error[m] or 0),
    )


def _general_rules(report):
    from statistics import fmean

    d = report["decision"]
    cells = {
        (rep, camera): bank["origen"]["general"]
        for rep, banks in report["replicas"].items()
        for camera, bank in banks.items()
    }
    d["balanceGeneral"] = {
        m: fmean(c[m]["u2"] for c in cells.values()) for m in d["balance"]
    }
    for name, metric in (("deltaCifrasGeneral", "cifras"), ("deltaAciertosGeneral", "estricto")):
        totals = {
            m: sum(c[m]["tramos"]["todas"][metric] for c in cells.values())
            for m in d["balance"]
        }
        d[name] = {m: total - totals[BASE] for m, total in totals.items()}
    for m, u2 in d["balanceGeneral"].items():
        if m == BASE:
            continue
        veto = d["vetos"][m]
        for (rep, camera), models in cells.items():
            a = models[m]
            if a["comun"] and a["maeComun"] - a["maeComun641S"] > 0.005 + EPS:
                veto.append({
                    "replica": rep, "condicion": camera, "motivos": ["maeComunGeneral"]
                })
        flags = []
        if u2 <= d["balanceGeneral"][BASE] + EPS:
            flags.append("u2General")
        if d["deltaAciertosGeneral"][m] <= 0:
            flags.append("aciertosGeneral")
        if d["deltaCifrasGeneral"][m] < 0:
            flags.append("cifrasGeneral")
        if flags:
            veto.append({"replica": "todas", "condicion": "general", "motivos": flags})
        d["elegibles"][m] = not veto
    d["lector"] = next(iter(rank(d)), BASE)


def _transitions(rows, predictions, bank):
    """Contar también los aciertos que cambian al corregir una cifra existente."""
    import numpy as np
    from evaluar612 import RANGES

    truth = np.asarray([r["verdad"] or 0 for r in rows], float)
    origins = np.asarray([r.get("origen", r.get("serie", "")) for r in rows])
    hits = {k: np.abs(np.asarray(v, float) - truth) < 0.5 for k, v in predictions.items()}
    for group, models in [(None, bank["modelos"]), *bank["origen"].items()]:
        mask = truth > 0
        if group is not None:
            mask &= origins == group
        for segment, (lo, hi) in RANGES.items():
            subset = mask & (truth >= lo) & (truth < hi)
            base = models[BASE]["tramos"][segment]
            for name, metrics in models.items():
                t = metrics["tramos"][segment]
                t["nuevosAciertos"] = int((subset & hits[name] & ~hits[BASE]).sum())
                t["aciertosPerdidos"] = int((subset & hits[BASE] & ~hits[name]).sum())
                if t["nuevosAciertos"] - t["aciertosPerdidos"] != t["estricto"] - base["estricto"]:
                    raise ValueError("Los cambios de acierto no concuerdan con los totales")


def _general_ci(cases, balance, repetitions):
    """Remuestreo pareado de las tres exposiciones en las familias generales."""
    import numpy as np
    from evaluar630 import BASE as historical, _joint

    # _joint usa el nombre histórico solo para identificar la primera columna.
    alias = {m: historical if m == BASE else f"m{i}" for i, m in enumerate(balance)}
    d = {"balance": {alias[m]: value for m, value in balance.items()}}
    subset = {}
    for rep, banks in cases.items():
        subset[rep] = {}
        for camera, (rows, pred) in banks.items():
            ix = [i for i, r in enumerate(rows) if r.get("origen", r.get("serie")) == "general"]
            selected = [dict(rows[i], serie="general") for i in ix]
            models = {k: np.asarray(pred[m], float)[ix] for m, k in alias.items()}
            subset[rep][camera] = selected, models
    ci = _joint(subset, d, repetitions)
    return {m: ci[k] for m, k in alias.items() if k in ci}


def evaluate(cases, repetitions=2000):
    from evaluar642 import evaluate as paired

    translated = {}
    for rep, banks in cases.items():
        translated[rep] = {}
        for camera, (rows, models) in banks.items():
            if BASE not in models:
                raise ValueError("Falta la referencia 641S")
            if not any(r.get("origen", r.get("serie")) == "general" for r in rows):
                raise ValueError("Falta el grupo general")
            translated[rep][camera] = (rows, _readers(models))
    report = swap_report(paired(translated, repetitions))
    for rep, banks in cases.items():
        for camera, (rows, predictions) in banks.items():
            _transitions(rows, predictions, report["replicas"][rep][camera])
    _general_rules(report)
    d = report["decision"]
    d["deltaU2GeneralIC95"] = _general_ci(cases, d["balanceGeneral"], repetitions)
    return report


def save(cases, report, work, cycle=649):
    """Mismos archivos de 642, con la columna de referencia rotulada 641S."""
    from evaluar630 import BASE as historical, save as export

    if next(iter(report["decision"]["balance"])) != BASE:
        raise ValueError("La primera columna debe ser 641S")
    export(cases, report, work, cycle)
    # El exportador fija el nombre histórico únicamente en esta cabecera.
    path = Path(work) / f"Cambios{cycle}.csv"
    with path.open("r+b") as f:
        header = f.readline()
        old = f",cambio,{historical},candidato".encode()
        if header.count(old) != 1:
            raise ValueError("Cabecera de Cambios incompatible")
        body = f.read()
        f.seek(0)
        f.write(header.replace(old, f",cambio,{BASE},candidato".encode()))
        f.write(body)
        f.truncate()
