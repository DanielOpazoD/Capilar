"""Barrido de referencias sobre las curvas programadas. No cambia la decisión T90."""

import argparse
import csv
import json
from pathlib import Path
from statistics import median

import numpy as np

HERE = Path(__file__).resolve().parent
GRID = np.arange(120, 191) / 2


def at_level(y, p):
    if y is None:
        return None
    f = np.flatnonzero(np.asarray(y) >= p / 100 - 1e-9)
    return float(f[0]) / 30 if len(f) else None


def sweep(rows):
    out = []
    for level in GRID:
        reached = [r["crossings"][str(level)] for r in rows]
        delta = [a - r["T"] for a, r in zip(reached, rows) if r["T"] and a is not None]
        count = lambda kind: sum(
            a is not None and r["case"] == kind for a, r in zip(reached, rows)
        )
        out.append(
            dict(
                level=level,
                arrivals=count("llega"),
                partial=count("detenida"),
                absent=count("nula"),
                medianShift=median(delta) if delta else None,
            )
        )
    return out


def personal(csv_path, curves_path):
    # Identificación local por ID sintético. Las dos filas ambiguas siguen sin asignar.
    curves = {
        r["key"]: np.array(r["a"]) / 100 for r in json.loads(curves_path.read_text())
    }
    with csv_path.open(encoding="utf-8-sig") as f:
        answers = list(csv.DictReader(f, delimiter=";"))
    pairs = []
    for r in answers:
        if not r["T90_s"] or r["respuesta_s"] == "duda":
            continue
        y = curves[r["id_sintetico"]]
        assert abs(at_level(y, 90) - float(r["T90_s"].replace(",", "."))) < 1e-4
        pairs.append((y, float(r["respuesta_s"].replace(",", "."))))
    assert len(pairs) == 8
    return individual(pairs)


def individual(pairs):
    # Mantener el denominador y descartar cortes incompletos para elegir el mínimo.
    diff = np.array(
        [
            [np.nan if (t := at_level(y, p)) is None else t - a for y, a in pairs]
            for p in GRID
        ]
    )
    complete = np.isfinite(diff).all(1)
    err = abs(diff[complete])
    grid = GRID[complete]
    best = int(np.argmin(err.mean(1)))
    test = []
    for i in range(len(pairs)):
        j = int(np.argmin(np.delete(err, i, axis=1).mean(1)))
        test.append(dict(level=float(grid[j]), error=float(err[j, i])))
    return dict(
        n=len(pairs),
        minimizer=grid[best],
        in_sample=err.mean(1)[best],
        omitted=test,
        leave_one_out_mae=np.mean([r["error"] for r in test]),
        sweep=[
            dict(
                level=p,
                n=int(np.isfinite(d).sum()),
                mae=float(np.nanmean(abs(d))) if np.isfinite(d).any() else None,
                hits=int((abs(d) < 0.5 - 1e-9).sum()),
            )
            for p, d in zip(GRID, diff)
        ],
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--personal", nargs=2, type=Path, metavar=("CSV", "CURVAS"))
    args = parser.parse_args()
    if args.personal:
        print(json.dumps(personal(*args.personal), indent=2, allow_nan=False))
    else:
        from banco444 import GROUPS, ROOT

        sets = {}
        for tag, group in GROUPS.items():
            # La curva es idéntica en los dos brazos. Cada mano cuenta una vez.
            rows = [
                r
                for s in group
                for r in json.loads((ROOT / f"meta/{s}.json").read_text())
                if not r["neighbor"]
            ]
            assert all(r["T"] == r["crossings"]["90.0"] for r in rows)
            sets[tag] = sweep(rows)
        (HERE / "Umbrales445.json").write_text(
            json.dumps(sets, indent=2, allow_nan=False) + "\n"
        )
