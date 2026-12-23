"""Construir un informe portátil y sin conexiones a partir de las lecturas guardadas."""

import csv
import json
from pathlib import Path

from metricas394 import mark

HERE = Path(__file__).resolve().parent
READERS = ("anterior", "previa", "ultima", "final")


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
        item["hypothesis"] = row["fit_family"]
        for k in ("fit_cross", "conjunto_event", "conjunto_ended"):
            item[k] = number(row[k])
        for k in ("prior", "multi", "fit", "stalled", "trace"):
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
    with (folder / "Evaluacion394.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    curves = json.loads((folder / "Curvas394.json").read_text())
    if len({r["key"] for r in rows}) != len(rows):
        raise ValueError("Identificadores repetidos")
    data = json.dumps(
        [prepare(r, curves[r["key"]]) for r in rows],
        ensure_ascii=False,
        allow_nan=False,
        separators=(",", ":"),
    ).replace("<", "\\u003c")
    text = (HERE / "informe394.html.in").read_text().replace("__CASES__", data)
    (folder / "Capilar394.html").write_text(text)


if __name__ == "__main__":
    main()
