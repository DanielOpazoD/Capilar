"""Auditoría descriptiva de controles y de sus llegadas emparejadas.

Se cuentan las mismas identidades en las tres exposiciones. Una separación
requiere acertar el T90 real de la llegada y abstenerse en su control.
No se usa la pareja para decidir ni para ajustar parámetros.
"""

import csv

import numpy as np

CAMERAS = ("base", "tono", "deriva")


def _count(old, new, true_old, true_new, true_t):
    """Matrices [cámara, familia]. Resultados por exposición y familia única."""
    prior, now = np.isfinite(old), np.isfinite(new)
    good_old, good = np.abs(true_old - true_t) < 0.5, np.abs(true_new - true_t) < 0.5
    joint = np.isfinite(true_new) & now
    before = good_old & ~prior
    after = good & ~now
    added = now & ~prior
    removed = prior & ~now
    return {
        "tomas": now.size,
        "previas": int(prior.sum()),
        "actuales": int(now.sum()),
        "nuevas": int(added.sum()),
        "evitadas": int(removed.sum()),
        "llegadasConAcierto": int(good.sum()),
        "ambasConCifra": int(joint.sum()),
        "ambasCercanas": int((joint & (np.abs(true_new - new) < 0.5)).sum()),
        "separadas": int(after.sum()),
        "gananSeparacion": int((~before & after).sum()),
        "pierdenSeparacion": int((before & ~after).sum()),
        "familias": now.shape[1],
        "familiasConAlarma": int(now.any(0).sum()),
        "familiasConAlarmaNueva": int(added.any(0).sum()),
        "familiasSinAlarmaAhora": int((prior.any(0) & ~now.any(0)).sum()),
        "familiasSeparadasEnTodas": int(after.all(0).sum()),
        "familiasAciertoSinAlarma": int((good.any(0) & ~now.any(0)).sum()),
    }


def _add(target, source):
    for k, v in source.items():
        if isinstance(v, dict):
            _add(target.setdefault(k, {}), v)
        else:
            target[k] = target.get(k, 0) + v


def _check(counter, metrics):
    """Las cuentas por causa han de reproducir los resultados del evaluador."""
    alarm = counter["pendiente"]
    controls = [q for label, q in counter.items() if label != "pendiente"]
    fields = (
        ("tomas", "controles", "tardios"),
        ("actuales", "fp", "anticipa"),
        ("nuevas", "fpNuevo", "anticipaNueva"),
        ("evitadas", "fpEvitado", "anticipaEvitada"),
    )
    for k, f, l in fields:
        if sum(v[k] for v in controls) != metrics[f] or alarm[k] != metrics[l]:
            raise ValueError("El desglose de alarmas no coincide con el balance")


def audit(cases, report, base):
    output = {"total": {}}
    for rep, banks in cases.items():
        rows = banks["base"][0]
        # No suponer que las escenas se guardan en bloques contiguos.
        index = {r["grupo"]: i for i, r in enumerate(rows) if r["caso"] == "llega"}
        paired = np.array([index[r["grupo"]] for r in rows])
        truth = np.asarray([r["verdad"] or np.nan for r in rows], float)[paired]
        origins = np.array([r.get("origen", r.get("serie")) for r in rows])
        causes = np.array([r["caso"] for r in rows])
        if len(set(zip(paired, causes, strict=True))) != len(rows):
            raise ValueError("Se repite una causa dentro de la misma familia")
        labels = sorted(set(causes) - {"llega"})
        models = {
            k: np.stack([banks[c][1][k] for c in CAMERAS])
            for k in report["decision"]["balance"]
        }
        output[rep] = {}
        for origin in ["total", *sorted(set(origins))]:
            valid = (
                (origins == origin) if origin != "total" else np.ones(len(rows), bool)
            )
            tables = output[rep][origin] = {
                key: {k: {} for k in models} for key in (*CAMERAS, "juntas")
            }
            for label in labels:
                ix = np.flatnonzero((causes == label) & valid)
                if not len(ix):
                    continue
                actual = paired[ix]
                for k, pred in models.items():
                    arrays = (
                        models[base][:, ix],
                        pred[:, ix],
                        models[base][:, actual],
                        pred[:, actual],
                    )
                    tables["juntas"][k][label] = _count(*arrays, truth[ix])
                    for i, c in enumerate(CAMERAS):
                        tables[c][k][label] = _count(
                            *(v[i : i + 1] for v in arrays), truth[ix]
                        )
            for c in CAMERAS:
                bank = report["replicas"][rep][c]
                metrics = (
                    bank["modelos"] if origin == "total" else bank["origen"][origin]
                )
                for k in models:
                    _check(tables[c][k], metrics[k])
        _add(output["total"], output[rep])
    return output


def write(data, path):
    with path.open("w", newline="", encoding="utf-8") as file:
        out = None
        for rep, origins in data.items():
            for origin, cameras in origins.items():
                for camera, models in cameras.items():
                    for k, counters in models.items():
                        for label, v in counters.items():
                            row = {
                                "replica": rep,
                                "origen": origin,
                                "camara": camera,
                                "lector": k,
                                "causa": label,
                                "tipo": "anticipacion"
                                if label == "pendiente"
                                else "fp",
                                **v,
                            }
                            if out is None:
                                out = csv.DictWriter(
                                    file, list(row), lineterminator="\n"
                                )
                                out.writeheader()
                            out.writerow(row)
