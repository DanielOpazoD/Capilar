"""Comparación de la misma regla sobre el búfer y el video escrito por AVFoundation."""

import gzip
import json

from lotes564 import HERE
from serie564 import analyze


def simple():
    ref = {"6": 6, "75": 7.5, "85": 8.5, "89": None, "nula": None, "0": None}
    for key, value in ref.items():
        info = dict(
            file=key + ".json",
            profile="inicial",
            t90=value,
            kind=(
                "control" if value is None else "llega" if value <= 8 else "pendiente"
            ),
            control=value is None,
            pending=value == 8.5,
            releaseUS=4_000_000,
        )
        yield info, json.loads((HERE / "muestras/pares" / info["file"]).read_text())


def stress():
    with gzip.open(HERE / "muestras/reto.json.gz", "rt") as f:
        data = json.load(f)
    for item in data["manifest"]["cases"]:
        yield item, data["records"][item["file"]]


def report(group):
    rows = []
    for item, capture in group:
        out = analyze(capture, item["releaseUS"])
        vals = {k: out[k]["cruceOptico"] for k in ("camara", "mov")}
        row = dict(
            item,
            **vals,
            confirmaCamara=out["camara"]["confirmadoEn"],
            confirmaMov=out["mov"]["confirmadoEn"],
        )
        rows.append(row)
    summary = {}
    for method in ["camara", "mov"]:
        eligible = [a for a in rows if a["kind"] == "llega"]
        errors = [abs(a[method] - a["t90"]) for a in eligible if a[method] is not None]
        bad = [a for a in rows if a["control"]]
        later = [a for a in rows if a["pending"]]
        summary[method] = dict(
            visibles=len(eligible),
            cifrasEnLlegadas=len(errors),
            aciertos=sum(int(e < 0.5) for e in errors),
            errorAbsoluto=sum(errors) / len(errors) if errors else None,
            controles=len(bad),
            falsos=sum(x[method] is not None for x in bad),
            pendientes=len(later),
            anticipaciones=sum(x[method] is not None for x in later),
        )
    return dict(resumen=summary, casos=rows)


if __name__ == "__main__":
    result = {"inicial": report(simple()), "reto": report(stress())}
    for key, q in result.items():
        print(key, q["resumen"])
        for v in q["casos"]:
            print(v["file"], v["camara"], v["mov"])
    (HERE / "Optica564.json").write_text(
        json.dumps(result, allow_nan=False, indent=2) + "\n"
    )
