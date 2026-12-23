"""Construir un informe portátil y sin conexiones a partir de las lecturas guardadas."""

import csv
import json
import math
from pathlib import Path

from grafico406 import graph
from metricas406 import mark

HERE = Path(__file__).resolve().parent
READERS = ("anterior", "ultima", "referencia", "final")


def number(v):
    return float(v) if v not in ("", None) else None


def prepare(row, curve):
    item = {
        k: row[k]
        for k in ("key", "seed", "sha", "tag", "family", "case", "light", "crf")
    }
    item["motion"] = int(row["motion"] in ("1", "True", "1.0"))
    item["glove"] = row["glove"] in ("1", "True")
    item["T"] = number(row["T"])
    item["limit"] = number(row["limit"])
    item["valid"] = row["valid"] in ("1", "True")
    item["flag"] = row.get("flag", "")
    item["contrast"] = number(row.get("contrast"))
    item["decision"] = row.get("decision", "")
    item["models"] = []
    for k in READERS:
        m = mark(row, k)
        item["models"].append(
            {
                "t": number(row[k + "_t"]),
                "side": number(row[k + "_side"]),
                **{
                    f: m[f]
                    for f in (
                        "valid",
                        "error",
                        "joint",
                        "early",
                        "controlFP",
                        "long",
                        "under",
                        "over",
                        "useful",
                    )
                    if m.get(f) or f == "error" and f in m
                },
            }
        )
    series = {}
    if item["valid"]:
        item["delta"] = float(row["origin"]) - float(row["start"])
        item["states"] = [number(row[k]) for k in ("P0", "Ps", "Pshort", "Plong")]
        if (
            any(p is None or not 0 <= p <= 1 for p in item["states"])
            or abs(sum(item["states"]) - 1) > 0.001
        ):
            raise ValueError(f"Estados inconsistentes en {row['key']}")
        for k in ("qsupport", "qzones", "clock", "near", "spread", "info", "postVote"):
            item[k] = number(row[k])
            if item[k] is not None and (
                not math.isfinite(item[k])
                or item[k] < 0
                or (k not in ("spread", "clock") and item[k] > 1.00001)
            ):
                raise ValueError(f"Indicador inválido en {k}")
        for k in ("prior", "multi", "trace"):
            series[k] = [
                round(100 * (v if k == "trace" else 1 - v), 4) for v in curve[k]
            ]
    if row["case"] != "nula":
        series["target"] = [round(100 * (1 - v), 4) for v in curve["target"]]
    if any(len(v) != 38 for v in series.values()):
        raise ValueError("Se esperaban 38 ventanas")
    item["curves"] = series
    return item


def main(folder=HERE):
    with (folder / "Evaluacion406.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    curves = json.loads((folder / "Curvas406.json").read_text())
    if len({r["key"] for r in rows}) != len(rows):
        raise ValueError("Identificadores repetidos")
    if not rows or set(curves) != {r["key"] for r in rows}:
        raise ValueError("Los perfiles y las lecturas no coinciden")
    data = json.dumps(
        [prepare(r, curves[r["key"]]) for r in rows],
        ensure_ascii=False,
        allow_nan=False,
        separators=(",", ":"),
    ).replace("<", "\\u003c")
    decision = json.loads((folder / "Resultados406.json").read_text())["gate"][
        "promote"
    ]
    if type(decision) is not bool:
        raise ValueError("Decisión inválida")
    status = (
        "El candidato cumple los criterios experimentales."
        if decision
        else "Se mantiene 376 como base experimental."
    )
    text = (
        (HERE / "informe406.html.in")
        .read_text()
        .replace("__DECISION__", status)
        .replace("__SPEED__", graph(folder))
        .replace("__CASES__", data)
    )
    (folder / "Capilar406.html").write_text(text)


if __name__ == "__main__":
    main()
