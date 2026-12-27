"""Laboratorio retrospectivo autónomo de Capilar 412."""

import csv
import json
import math
from pathlib import Path

from metricas412 import mark

HERE = Path(__file__).resolve().parent
READERS = ("anterior", "referencia", "prev406", "final")
SPEED = ("406", "independiente", "orden", "distancia", "ambos", "conjunto")


def number(raw):
    if raw in (None, ""):
        return None
    value = float(raw)
    if not math.isfinite(value):
        raise ValueError("Valor no finito")
    return value


def prepare(row, curve):
    item = {
        k: row[k]
        for k in ("key", "seed", "tag", "family", "light", "crf", "case", "decision")
    }
    for k in ("glove", "motion", "valid"):
        item[k] = row[k] in ("1", "1.0", "True")
    for k in ("limit", "T", "contrast"):
        item[k] = number(row[k])
    item["models"] = []
    for k in READERS:
        m = mark(row, k)
        item["models"].append(
            {
                **{s: v for s, v in m.items() if v or s == "error"},
                "side": number(row[k + "_side"]),
                "t": number(row[k + "_t"]),
            }
        )
    signals = {}
    if item["valid"]:
        item["delta"] = number(row["origin"]) - number(row["start"])
        item["rival"] = number(row["rival"])
        if item["rival"] is None or not 0 <= item["rival"] <= 1:
            raise ValueError("Falta la probabilidad rival de 411")
        for k in ("priorMedian", "conjunto_median"):
            item[k] = number(row.get(k))
        for k in ("prior", "multi", "trace"):
            signals[k] = [round(100 * v, 4) for v in curve[k]]
    if row["case"] != "nula":
        signals["target"] = [round(100 * v, 4) for v in curve["target"]]
    if any(len(v) != 38 for v in signals.values()):
        raise ValueError("Cada trayectoria requiere 38 ventanas")
    item["curves"] = signals
    return item


def main(folder=HERE):
    folder = Path(folder)
    with (folder / "Evaluacion412.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    curves = json.loads((folder / "Curvas412.json").read_text())
    results = json.loads((folder / "Resultados412.json").read_text())
    tests = json.loads((folder / "Velocidad412.json").read_text())
    if not rows or len(curves) != len(rows) or set(curves) != {r["key"] for r in rows}:
        raise ValueError("No coinciden perfiles y evaluación")
    if any(
        len(tests[k]["means"]) != 3 or not 0 <= tests[k]["ordered"] <= tests[k]["n"]
        for k in SPEED
    ):
        raise ValueError("Datos incompletos de velocidad")
    cases = [prepare(row, curves[row["key"]]) for row in rows]
    for i, k in enumerate(READERS):
        for f in ("joint", "valid", "fp", "early", "useful", "under", "over", "long"):
            if (
                sum(r["models"][i].get(f, 0) for r in cases)
                != results["both"]["all"][k][f]
            ):
                raise ValueError(f"Discrepancia en el lector {k}, campo {f}")
    gate = results["gate"]
    if (
        type(gate["promote"]) is not bool
        or all(gate["criteria"].values()) != gate["promote"]
    ):
        raise ValueError("Decisión inconsistente")
    payload = {"rows": cases, "speed": {k: tests[k] for k in SPEED}, "gate": gate}
    text = (
        (HERE / "informe412.html.in")
        .read_text()
        .replace(
            "__DATA__",
            json.dumps(
                payload, ensure_ascii=False, allow_nan=False, separators=(",", ":")
            ).replace("<", "\\u003c"),
        )
    )
    (folder / "Capilar412.html").write_text(text)


if __name__ == "__main__":
    main()
