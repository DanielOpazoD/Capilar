"""Diagnóstico de las redes antes de la selección de cifras. No estima cobertura.

Con entorno.sh cargado, ejecutar contraste631.py para desarrollo y añadir
--examen una vez congelados los lectores para las dos réplicas.
"""

import argparse
import json

import numpy as np
from evaluar612 import RANGES

from banco630 import CAMERAS, SPLITS, WORK

NETWORKS = ("control", "trained", "624", "631")


def load(split):
    from inferir631 import cached

    start, count = SPLITS[split]
    rows, banks = [], {}
    for camera in CAMERAS:
        bank = split + camera
        labels = json.loads((WORK / f"{bank}.json").read_bytes())
        if rows and rows != labels:
            raise ValueError("Se rompió el emparejamiento entre exposiciones")
        rows = labels
        _, f, g = cached(bank)
        banks[camera] = {
            "control": (g["control"], g["cleanScore"]),
            "trained": (g["trained"], g["trainedScore"]),
            "624": (f["t"], f["score"]),
            "631": (g["t"], g["score"]),
        }
    if len(rows) != 8 * count or any(
        r["id"] != f"{start + j // 8}.{j % 8}" for j, r in enumerate(rows)
    ):
        raise ValueError("Identidad u orden de las observaciones incorrectos")
    return rows, banks


def separation(scores, cases):
    # AUC frente a todas las llegadas y orden frente a la de la misma familia.
    same = np.repeat(scores[::8], 8)
    arrivals = np.sort(scores[::8])
    out = {}
    groups = {"controles": ~np.isin(cases, ["llega", "pendiente"])}
    groups.update({k: cases == k for k in np.unique(cases) if k != "llega"})
    for name, ix in groups.items():
        neg = scores[ix]
        a = np.searchsorted(arrivals, neg, side="left")
        b = np.searchsorted(arrivals, neg, side="right")
        out[name] = {
            "n": len(neg),
            "auc": float(1 - (a + b).mean() / (2 * len(arrivals))),
            "pareada": float(((same[ix] > neg) + 0.5 * (same[ix] == neg)).mean()),
        }
    return out


def summarize(*splits):
    rows = [r for labels, _ in splits for r in labels]
    cases = np.array([r["caso"] for r in rows])
    y = np.array([r["verdad"] or 0 for r in rows], float)
    ids = np.arange(len(rows)) % 8
    if (
        not len(rows)
        or len(rows) % 8
        or not np.array_equal(ids == 0, cases == "llega")
        or not np.array_equal(ids == 7, cases == "pendiente")
        or not np.array_equal(ids == 0, y > 0)
        or not np.all((0 <= y) & (y <= 8))
    ):
        raise ValueError("Familias incompletas o referencias incompatibles")
    answer = {k: {} for k in CAMERAS}
    for net in NETWORKS:
        for camera in CAMERAS:
            pairs = [np.asarray(banks[camera][net], float) for _, banks in splits]
            if any(
                p.shape != (2, len(labels)) or not np.isfinite(p).all()
                for p, (labels, _) in zip(pairs, splits, strict=True)
            ):
                raise ValueError("No se permite descartar observaciones")
            t, score = np.concatenate(pairs, axis=1)
            if camera == "base":
                base = t
            result = {}
            for key, (low, high) in RANGES.items():
                ix = (y > 0) & (y >= low) & (y < high)
                error = t[ix] - y[ix]
                shift = abs(t[ix] - base[ix])
                result[key] = (
                    {
                        "n": len(error),
                        "estricto": int((abs(error) < 0.5).sum()),
                        "mae": float(abs(error).mean()),
                        "sesgo": float(error.mean()),
                        "cambioMedio": float(shift.mean()),
                        "cambioP95": float(np.quantile(shift, 0.95)),
                    }
                    if len(error)
                    else {"n": 0}
                )
            answer[camera][net] = {
                "tramos": result,
                "separacion": separation(score, cases),
            }
    return answer


def main(exam):
    mode = "examen" if exam else "desarrollo"
    banks = {s: load(s) for s in (("e630", "f630") if exam else ("d630",))}
    report = {k: summarize(v) for k, v in banks.items()}
    if exam:
        report["conjunto"] = summarize(*banks.values())
    path = WORK / f"contraste631_{mode}.json"
    path.write_text(json.dumps(report, allow_nan=False, indent=2))
    print(path)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--examen", action="store_true")
    main(cli.parse_args().examen)
