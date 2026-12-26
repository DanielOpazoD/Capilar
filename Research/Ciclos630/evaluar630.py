"""Comparación retrospectiva frente a 629 en las tres exposiciones de cada familia.

cases[replica][condicion] = (filas, {"629": base, "candidato": cifras, ...}).
Las predicciones son vectores en segundos con NaN para abstenerse. Se conservan
los denominadores incluso cuando el lector no produce ninguna cifra.
"""

import csv
import json
from collections import Counter
from pathlib import Path

import numpy as np
from evaluar612 import paired, verify
from evaluar618 import measures

BASE = "629"
CONDITIONS = ("base", "tono", "deriva")


def _prepare(cases):
    """Por familia y exposición hay una llegada, seis controles y un pendiente."""
    prepared, used = {}, set()
    models = None
    if not cases:
        raise ValueError("Faltan réplicas")
    for replica, banks in cases.items():
        if set(banks) != set(CONDITIONS):
            raise ValueError("Se requieren las tres exposiciones")
        prepared[replica] = {}
        original = None
        for key in CONDITIONS:
            rows, observed = banks[key]
            if models is None:
                models = [BASE] + [m for m in observed if m != BASE]
            if set(observed) != set(models):
                raise ValueError("Los lectores tienen que ser los mismos en cada serie")
            rows = [dict(r, serie=r.get("origen", r.get("serie", ""))) for r in rows]
            fields = ("id", "grupo", "caso", "verdad", "tardio", "serie")
            identity = [tuple(r.get(k) for k in fields) for r in rows]
            if original is None:
                original = identity
                counts = Counter(r["grupo"] for r in rows)
                if set(counts.values()) != {8} or used.intersection(counts):
                    raise ValueError("Faltan tomas o se repiten familias")
                for label in ("llega", "pendiente"):
                    families = [r["grupo"] for r in rows if r["caso"] == label]
                    if len(families) != len(counts) or set(families) != set(counts):
                        raise ValueError("Faltan llegadas o pendientes por familia")
                if len({(r["grupo"], r["serie"]) for r in rows}) != len(counts):
                    raise ValueError("Familia en varios estratos")
                used.update(counts)
            elif original != identity:
                raise ValueError("Cambiaron las referencias o el orden entre cámaras")
            predictions = {k: np.asarray(observed[k], float) for k in models}
            for arr in predictions.values():
                verify(rows, arr)
            prepared[replica][key] = (rows, predictions)
    return prepared


def _measure(rows, d, b):
    a = measures(rows, d, b, BASE)
    y = np.array([r["verdad"] or 0 for r in rows])
    gain = (y > 0) & np.isfinite(d) & ~np.isfinite(b)
    a["maeGanadas"] = float(np.mean(abs(d[gain] - y[gain]))) if gain.any() else None
    a["aciertosGanados"] = int((abs(d[gain] - y[gain]) < 0.5).sum())
    return a


def _condition(rows, models, repetitions):
    reference = models[BASE]
    out = {k: _measure(rows, v, reference) for k, v in models.items()}
    diffs = {
        k: paired(rows, v, reference, repetitions)
        for k, v in models.items()
        if k != BASE
    }
    origins = {}
    for origin in sorted({r["serie"] for r in rows}):
        ix = [i for i, r in enumerate(rows) if r["serie"] == origin]
        sub = [rows[i] for i in ix]
        origins[origin] = {
            k: _measure(sub, v[ix], reference[ix]) for k, v in models.items()
        }
    return {"modelos": out, "diferencias": diffs, "origen": origins}


def _family_u2(rows, models):
    # Con 1 llegada, 6 controles y 1 pendiente por familia, la media de estas
    # contribuciones coincide exactamente con el U2 de la condición.
    _, index = np.unique([r["grupo"] for r in rows], return_inverse=True)
    origin = np.asarray([r["serie"] for r in rows])
    y = np.array([r["verdad"] or 0 for r in rows], float)
    late = np.array([r["caso"] == "pendiente" for r in rows])
    penalty = np.where(late, -2.0, -2.0 / 6)
    values = []
    for d in models.values():
        points = np.where(y > 0, np.where(abs(d - y) < 0.5, 1.0, -1.0), penalty)
        values.append(np.bincount(index, weights=np.where(np.isfinite(d), points, 0)))
    family = np.column_stack(values)
    strata = [np.unique(index[origin == k]) for k in np.unique(origin)]
    return 100 * (family - family[:, :1]), strata


def _joint(cases, decision, repetitions):
    """Una extracción incluye las tres cámaras y todos los lectores del grupo."""
    rng = np.random.default_rng(630)
    names = list(decision["balance"])
    draws = np.zeros((repetitions, len(names)))
    diff = np.zeros(len(names))
    families = 0
    for replica in sorted(cases):
        banks = cases[replica]
        values = []
        for key in CONDITIONS:
            arr, strata = _family_u2(*banks[key])
            values.append(arr)
        family = np.mean(values, axis=0)
        families += len(family)
        diff += family.mean(axis=0) / len(cases)
        for first in range(0, repetitions, 100):
            sample = draws[first : first + 100]
            for ids in strata:
                take = rng.choice(ids, size=(len(sample), len(ids)))
                sample += family[take].sum(axis=1) / (len(family) * len(cases))
    out = {}
    for j, name in enumerate(names):
        expected = decision["balance"][name] - decision["balance"][BASE]
        if not np.isclose(expected, diff[j], atol=1e-9, rtol=0):
            raise ValueError("Incoherencia del U2 por familia")
        if families >= 20:
            out[name] = [expected, *np.quantile(draws[:, j], [0.025, 0.975]).tolist()]
    return out


def choose(replicas):
    """Los falsos positivos evitados nunca compensan una alarma nueva."""
    cells = {(r, c): x["modelos"] for r, v in replicas.items() for c, x in v.items()}
    balance, timing, reasons = {}, {}, {}
    for name in next(iter(cells.values())):
        models = [m[name] for m in cells.values()]
        balance[name] = float(np.mean([a["u2"] for a in models]))
        delta, veto = [], []
        for (rep, cond), m in cells.items():
            a = m[name]
            errors = []
            for key in ("fpNuevo", "anticipaNueva"):
                if a[key]:
                    errors.append(key)
            if a["comun"]:
                change = a["maeComun"] - a["maeComun629"]
                delta.append(change)
                if change > 0.005 + 1e-12:
                    errors.append("maeComun")
            elif a["tramos"]["todas"]["perdidas"] or (
                a["maeGanadas"] is not None and a["maeGanadas"] >= 0.5
            ):
                errors.append("sinComunes")
            if errors:
                veto.append({"replica": rep, "condicion": cond, "motivos": errors})
        timing[name] = float(np.mean(delta)) if delta else None
        reasons[name] = veto
    allowed = {k: not v for k, v in reasons.items()}
    options = [BASE] + [
        k for k in balance if allowed[k] and balance[k] > balance[BASE] + 1e-12
    ]
    winner = max(options, key=lambda k: (balance[k], -(timing[k] or 0)))
    return {
        "lector": winner,
        "elegibles": allowed,
        "balance": balance,
        "cambioErrorComun": timing,
        "vetos": reasons,
    }


def evaluate(cases, *, repetitions=2000):
    if not isinstance(repetitions, int) or repetitions <= 0:
        raise ValueError("Número de remuestreos inválido")
    cases = _prepare(cases)
    replicas = {
        r: {c: _condition(rows, models, repetitions) for c, (rows, models) in v.items()}
        for r, v in cases.items()
    }
    decision = choose(replicas)
    decision["deltaU2IC95"] = _joint(cases, decision, repetitions)
    return {"replicas": replicas, "decision": decision, "remuestreos": repetitions}


def save(cases, report, work, cycle=630):
    """Exportar también las identidades de cada falsa alarma nueva o evitada."""
    work = Path(work)
    work.mkdir(parents=True, exist_ok=True)
    for stem, obj in (("Resultados", report), ("Decision", report["decision"])):
        (work / f"{stem}{cycle}.json").write_text(
            json.dumps(obj, indent=2, allow_nan=False, ensure_ascii=False) + "\n"
        )
    with (work / f"Resumen{cycle}.csv").open("w", newline="") as f:
        writer = None
        for rep, banks in report["replicas"].items():
            for cond, bank in banks.items():
                groups = [("total", bank["modelos"]), *bank["origen"].items()]
                for origin, models in groups:
                    for m, a in models.items():
                        overall = {
                            k: x for k, x in a.items() if not isinstance(x, dict)
                        }
                        for segment, t in a["tramos"].items():
                            row = {
                                "replica": rep,
                                "condicion": cond,
                                "origen": origin,
                                "lector": m,
                                "tramo": segment,
                            }
                            if segment == "todas":
                                row.update(overall)
                            row.update(t)
                            if writer is None:
                                writer = csv.DictWriter(
                                    f, fieldnames=list(row), lineterminator="\n"
                                )
                                writer.writeheader()
                            writer.writerow(row)
    with (
        (work / f"Predicciones{cycle}.csv").open("w", newline="") as a,
        (work / f"Cambios{cycle}.csv").open("w", newline="") as b,
    ):
        pred, changes = [csv.writer(f, lineterminator="\n") for f in (a, b)]
        names = list(report["decision"]["balance"])
        labels = [
            "replica",
            "condicion",
            "origen",
            "id",
            "grupo",
            "caso",
            "T90",
            "tardio",
            "fallo",
        ]
        pred.writerow(labels + names)
        changes.writerow(labels + ["lector", "cambio", BASE, "candidato"])
        for rep, banks in cases.items():
            for cond, (rows, models) in banks.items():
                for i, r in enumerate(rows):
                    tag = [
                        rep,
                        cond,
                        r.get("origen", r.get("serie", "")),
                        r["id"],
                        r["grupo"],
                        r["caso"],
                        r["verdad"],
                        r.get("tardio"),
                        r.get("fallo"),
                    ]
                    vals = [
                        float(models[k][i]) if np.isfinite(models[k][i]) else None
                        for k in names
                    ]
                    pred.writerow(tag + vals)
                    if r["caso"] == "llega":
                        continue
                    for m, v in zip(names[1:], vals[1:], strict=True):
                        if (v is None) != (vals[0] is None):
                            if r["caso"] == "pendiente":
                                event = (
                                    "anticipaEvitada" if v is None else "anticipaNueva"
                                )
                            else:
                                event = "fpEvitado" if v is None else "fpNuevo"
                            changes.writerow(tag + [m, event, vals[0], v])
