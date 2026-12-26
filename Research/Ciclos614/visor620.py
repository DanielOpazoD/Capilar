"""Genera un visor autónomo de sensibilidad al ajuste local, con una alarma simulada ilustrativa."""

import argparse
import csv
import json
import math
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1] / "build/ciclos614"
DEST = HERE / "Capilar620.html"
MODELS = ("612R", "617S", "618", "619", "620")
BANKS = ("control620", "swift620", "luz620", "tono620")


def _number(s):
    if not s:
        return None
    v = float(s)
    if not math.isfinite(v) or not 0 < v <= 8:
        raise ValueError(f"Tiempo fuera del intervalo (0, 8], {v}")
    return v


def _add(totals, row):
    """Conservar numeradores y denominadores antes de cualquier mezcla."""
    ref = _number(row["T90"])
    if (ref is not None) != (row["caso"] == "llega"):
        raise ValueError(f"Referencia incoherente en {row['id']}")
    predictions = {m: _number(row[m]) for m in MODELS}
    before = predictions["618"]
    common = all(d is not None for d in predictions.values())
    for model, d in predictions.items():
        s = totals[model]
        if ref is None:
            late = row["caso"] == "pendiente"
            s["late" if late else "neg"] += 1
            if d is not None:
                s["early" if late else "fp"] += 1
                if predictions["612R"] is None:
                    s["newEarly" if late else "newFp"] += 1
            continue
        s["n"] += 1
        issued = d is not None
        hit = issued and abs(d - ref) < 0.5
        old_hit = before is not None and abs(before - ref) < 0.5
        s["won"] += hit and not old_hit
        s["lost"] += old_hit and not hit
        if ref >= 7.5:
            s["boundary"] += 1
            s["boundaryHit"] += hit
            s["boundaryLost"] += old_hit and not hit
            s["withdrawn"] += old_hit and not issued
        if issued:
            s["issued"] += 1
            s["hit"] += hit
            s["abs"] += abs(d - ref)
            s["bias"] += d - ref
            if common:
                s["common"] += 1
                s["commonAbs"] += abs(d - ref)
            if before is not None:
                s["paired"] += 1
                s["delta"] += abs(d - ref) - abs(before - ref)


def aggregate(path):
    series = {k: {m: Counter() for m in MODELS} for k in BANKS}
    ids = {k: {} for k in BANKS}
    groups = {k: set() for k in BANKS}
    alarms = {}
    with Path(path).open(newline="") as f:
        for row in csv.DictReader(f):
            k, key = row["serie"], row["id"]
            if k not in series or not key or key in ids[k]:
                raise ValueError(f"Serie inesperada o toma duplicada {k} {key}")
            ids[k][key] = tuple(row[x] for x in ("grupo", "caso", "T90", "tardio"))
            groups[k].add(row["grupo"])
            _add(series[k], row)
            if (
                k in BANKS[2:]
                and row["caso"] == "mixta"
                and not row["612R"]
                and not row["617S"]
                and row["618"]
                and row["620"]
            ):
                alarms.setdefault(key, {})[k] = _number(row["620"])
    if not all(ids.values()) or ids["luz620"] != ids["tono620"]:
        raise ValueError("Faltan series o las tomas no tienen la misma referencia")
    seen = set()
    for k in BANKS[:3]:
        if seen & groups[k]:
            raise ValueError("Familias repetidas en un mismo escenario")
        seen.update(groups[k])
    return {
        "alarm": next(
            (dict(id=k, **a) for k, a in alarms.items() if len(a) == 2), None
        ),
        "series": series,
        "models": MODELS,
        "families": len(seen),
        "pairs": len(groups["tono620"]),
    }


def render(work=WORK, dest=DEST):
    data = aggregate(Path(work) / "Predicciones620.csv")
    text = (HERE / "panel620.html.in").read_text()
    marker = "/*DATOS620*/"
    if text.count(marker) != 1:
        raise ValueError("Marcador inválido")
    payload = json.dumps(data, separators=(",", ":"), allow_nan=False)
    Path(dest).write_text(text.replace(marker, payload.replace("<", r"\u003c")))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--directorio", type=Path, default=WORK)
    cli.add_argument("--salida", type=Path, default=DEST)
    args = cli.parse_args()
    render(args.directorio, args.salida)
