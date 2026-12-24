"""Sensibilidad al corte de recuperación. Ninguna respuesta personal se publica en Git."""

import argparse
import csv
import json
from collections import Counter
from pathlib import Path
from statistics import mean, median

import numpy as np

from extraer456 import HERE, development

CUTS = (85.0, 88.5, 90.0, 95.0)


def at_level(y, p):
    if y is None:
        return None
    y = np.asarray(y)
    if (
        y.shape != (301,)
        or not np.isfinite(y).all()
        or (np.diff(y) < -1e-8).any()
        or y.min() < -1e-8
        or y.max() > 1 + 1e-8
    ):
        raise ValueError(
            "Se requieren 301 fracciones ordenadas de la recuperación programada"
        )
    ids = np.flatnonzero(y >= p / 100 - 1e-9)
    return int(ids[0]) / 30 if len(ids) else None


def stats(y):
    return {
        "n": len(y),
        "mae": mean(map(abs, y)) if y else None,
        "bias": mean(y) if y else None,
        "hits": sum(abs(x) < 0.5 - 1e-9 for x in y),
    }


def simulated():
    # Una trayectoria por mano y situación. Las copias de códec no son independientes.
    rows = [r for r in development() if not r["crf"]]
    if len({r["pair"] for r in rows}) != 48 or Counter(r["case"] for r in rows) != {
        "llega": 16,
        "detenida": 16,
        "nula": 16,
    }:
        raise ValueError("Se esperaba desarrollo 454")
    out = {}
    for cut in CUTS:
        t = [at_level(r["recovery"], cut) for r in rows]
        if t != [r["crossings"][str(cut)] for r in rows]:
            raise ValueError("Cruce incoherente")
        sub = {
            case: sum(
                a is not None and r["case"] == case
                for a, r in zip(t, rows, strict=True)
            )
            for case in ("llega", "detenida", "nula")
        }
        for band, lo, hi in [("todos", 0, 11), ("lentos", 6, 8)]:
            shifts = [
                a - r["T"]
                for a, r in zip(t, rows, strict=True)
                if r["T"] and lo <= r["T"] < hi and a is not None
            ]
            sub[band] = dict(
                eligible=sum(bool(r["T"]) and lo <= r["T"] < hi for r in rows),
                medianShift=median(shifts) if shifts else None,
                **stats(shifts),
            )
        out[str(cut)] = sub
    return out


def human(rows, p):
    """Compara siempre las mismas ocho respuestas con un T90 definido."""
    answered = [(r, v) for r, v in rows if r["T"] and v is not None]
    common = []
    diff = []
    lower = []
    possible = []
    for r, v in answered:
        t = at_level(r["curve"], p)
        if t is not None:
            diff.append(v - t)
            if at_level(r["curve"], max(CUTS)) is not None:
                common.append(v - t)
        else:
            # El objetivo no se observó. Si se alcanzara después de los 10 s,
            # este sería el mínimo error compatible con el fin de la ventana.
            lower.append(max(0.0, 10.0 - v))
    for r, v in rows:
        if not r["T"]:
            t = at_level(r["curve"], p)
            if t is not None and v is not None:
                possible.append(v - t)
    return {
        "eligible": len(answered),
        "censored": len(lower),
        "available": stats(diff),
        "common": stats(common),
        "conditionalLowerMAE": mean([*map(abs, diff), *lower]) if answered else None,
        "partialReached": sum(
            not r["T"] and at_level(r["curve"], p) is not None for r, _ in rows
        ),
        "partialAnswers": stats(possible),
    }


def pilot(csv_path, curves_path, unordered):
    records = json.loads(curves_path.read_text())
    with csv_path.open(encoding="utf-8-sig") as f:
        observed = list(csv.DictReader(f, delimiter=";"))
    ref = {r["key"]: {"T": r["T"], "curve": np.asarray(r["a"]) / 100} for r in records}
    if (
        len(observed) != 12
        or len(ref) != 12
        or set(ref) != {x["id_sintetico"] for x in observed}
    ):
        raise ValueError("Se requieren las doce tomas originales del piloto 441")
    ambiguous = []
    known = []
    for row in observed:
        item = ref[row["id_sintetico"]]
        if item["T"] != at_level(item["curve"], 90):
            raise ValueError("Referencias incompatibles")
        val = row["respuesta_s"]
        if val == "sin asignar":
            if item["T"] or abs(item["curve"][-1] - 0.89) > 1e-7:
                raise ValueError(
                    "Solo se admite ambigüedad en las dos detenciones del 89 %"
                )
            ambiguous.append(item)
        else:
            known.append(
                (item, None if val == "duda" else float(val.replace(",", ".")))
            )
    if (
        len(ambiguous),
        sum(bool(r["T"]) and v is not None for r, v in known),
        sum(v is None for _, v in known),
    ) != (2, 8, 1):
        raise ValueError("Comprobación del recuento fallida")
    if len(unordered) != 2 or not all(np.isfinite(x) and x >= 0 for x in unordered):
        raise ValueError(
            "Se necesitan dos duraciones válidas para los controles ambiguos"
        )
    # Se presentan las dos asignaciones de los controles, sin elegir entre ellas.
    output = {}
    for p in CUTS:
        options = [
            human(known + list(zip(ambiguous, t, strict=True)), p)
            for t in (unordered, unordered[::-1])
        ]
        left, right = options
        alt_a = left.pop("partialAnswers")
        alt_b = right.pop("partialAnswers")
        if left != right:
            raise ValueError("La ambigüedad cambió el análisis principal")
        output[str(p)] = dict(left, partialOptions=[alt_a, alt_b])
    return {
        "trials": 12,
        "oneObserver": True,
        "uncertain": 1,
        "complete": 9,
        "partial": 3,
        "cuts": output,
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--piloto", nargs=2, type=Path, metavar=("CSV", "CURVAS"))
    cli.add_argument("--ambiguas", nargs=2, type=float, metavar=("A", "B"))
    args = cli.parse_args()
    if bool(args.piloto) != bool(args.ambiguas):
        cli.error("Se requieren --piloto y --ambiguas juntos")
    if args.piloto:
        print(json.dumps(pilot(*args.piloto, args.ambiguas), indent=2, allow_nan=False))
    else:
        (HERE / "Umbrales457.json").write_text(
            json.dumps(simulated(), indent=2, allow_nan=False) + "\n"
        )
