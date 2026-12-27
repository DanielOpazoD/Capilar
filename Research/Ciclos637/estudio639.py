"""Contrastar el reloj antes de aceptar o rechazar una cifra. Sin uso en la lectura."""

import argparse
import json

import numpy as np

from banco637 import CAMERAS, EXAM, WORK, cached, rows


def summary(y, fields):
    info = {}
    for label, use in {
        "hasta8": (y > 0) & (y <= 8),
        "de6a8": (y >= 6) & (y <= 8),
        "de75a8": (y >= 7.5) & (y <= 8),
        "de8a85": (y > 8) & (y <= 8.5),
        "de8a10": y > 8,
    }.items():
        n = int(use.sum())
        results = info[label] = {"n": n}
        if not n:
            continue
        for key, clock in fields.items():
            error = clock[use] - y[use]
            results[key] = {
                "sesgo": float(error.mean()),
                "mae": float(abs(error).mean()),
                "aciertos": int((abs(error) < 0.5).sum()),
                "fechasHasta8": int((clock[use] <= 8).sum()),
            }
    return info


def clock_comparison(bank):
    frame = rows(bank)
    y = np.array([r["verdad"] or r["tardio"] or 0.0 for r in frame])
    _, f, g = cached(bank)
    with np.load(WORK / f"{bank}_638.npz") as h:
        clocks = {
            "624": f["t"],
            "631": g["t"],
            "limitado": h["control"],
            "extendido": h["trained"],
            "conjunto": h["t"],
        }
        if not all(
            t.shape == y.shape and np.isfinite(t).all() for t in clocks.values()
        ):
            raise ValueError("Cachés incompatibles con las referencias")
        return y, clocks


def run(exam):
    splits = list(EXAM) if exam else ["k636"]
    result = {}
    for c in CAMERAS:
        y, fields = zip(*(clock_comparison(s + c) for s in splits), strict=True)
        clocks = {k: np.concatenate([v[k] for v in fields]) for k in fields[0]}
        result[c] = summary(np.concatenate(y), clocks)
        for key in ("de75a8", "de8a85"):
            t = result[c][key]
            print(c, key, t["n"], {k: round(t[k]["mae"], 4) for k in clocks})
    name = "Relojes642.json" if exam else "Relojes639.json"
    (WORK / name).write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--examen", action="store_true")
    run(parser.parse_args().examen)
