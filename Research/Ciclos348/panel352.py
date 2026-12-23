"""Visor de investigación sin red. Solo se incluyen datos simulados."""

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def dataset():
    def obj(name):
        return json.loads((ROOT / (name + ".json")).read_text())

    report = obj("Resultados352")
    sample = []
    curves = {}
    fields = [
        "key",
        "seed",
        "slot",
        "bank",
        "family",
        "light",
        "glove",
        "T",
        "limit",
        "base_t",
        "base_side",
        "mezcla_t",
        "mezcla_side",
        "obs_start",
        "start",
        "net_t",
        "net_anterior",
        "net_lineal",
    ]
    for k in ("Examen", "Replica"):
        with (ROOT / (k + "352.csv")).open() as f:
            for r in csv.DictReader(f):
                sample.append({a: r[a] for a in fields})
        for key, r in obj(k + "Curvas352").items():
            curves[key] = {
                a: r[a] for a in ("visible", "zona", "forma", "verdad", "pred")
            }
    return {
        "report": report,
        "rows": sample,
        "curves": curves,
        "collision": obj("Caso348"),
        "diagnostics": obj("Diagnostico352"),
    }


if __name__ == "__main__":
    raw = json.dumps(
        dataset(), allow_nan=False, separators=(",", ":"), ensure_ascii=False
    ).replace("<", "\\u003c")
    page = (ROOT / "panel.html.in").read_text().replace("__DATA__", raw)
    (ROOT / "Capilar352.html").write_text(page)
