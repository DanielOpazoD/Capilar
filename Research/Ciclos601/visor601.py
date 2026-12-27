"""Compone el informe local con frecuencias por intervalo y un ejemplo retrospectivo."""

import csv
import json

from datos601 import HERE, WORK


def render():
    results = json.loads((WORK / "Resultados601.json").read_text())
    sample = {}
    if "original" in results:
        with (WORK / "Predicciones601.csv").open() as f:
            for row in csv.DictReader(f):
                if row["familia"] != "5967338" or row["caso"] not in (
                    "llega",
                    "sombra",
                    "mixta",
                ):
                    continue
                sample.setdefault(row["caso"], {})[row["modelo"]] = {
                    k: float(row[k]) if row[k] else None
                    for k in ("p_cruce", "p_tejido", "estimacion_s", "referencia_s")
                }
        assert len(sample) == 3 and all(len(m) == 2 for m in sample.values())
    doc = json.dumps(
        {"r": results, "sample": sample},
        ensure_ascii=False,
        separators=(",", ":"),
        allow_nan=False,
    )
    template = (HERE / "informe601.html").read_text()
    assert template.count("/*BANCO*/") == 1
    (WORK / "Capilar601.html").write_text(template.replace("/*BANCO*/", doc))


if __name__ == "__main__":
    render()
