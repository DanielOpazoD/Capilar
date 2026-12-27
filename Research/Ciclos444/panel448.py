"""Publicar solo agregados del banco y las pruebas de sensibilidad."""

import json
from pathlib import Path

folder = Path(__file__).parent


def data(file):
    return json.loads((folder / file).read_text())


def build():
    cuts = data("Umbrales445.json")
    results = data("Resultados448.json")
    pairs = data("Contraste448.json")
    levels = [
        dict(
            p=a["level"],
            pos=a["arrivals"] + b["arrivals"],
            stops=a["partial"] + b["partial"],
            t=[a["medianShift"], b["medianShift"]],
        )
        for a, b in zip(cuts["examen"], cuts["replica"], strict=True)
    ]
    groups = [
        "total",
        "principal",
        "vecino",
        "lentos",
        "banda0",
        "banda1",
        "banda2",
        "examen",
        "replica",
        "crf18",
        "crf28",
    ]
    bundle = dict(
        levels=levels,
        results={
            k: {m: results[k][m] for m in ["376", "442", "448", "soloTiempo"]}
            for k in groups
        },
        codec=pairs["all"],
    )
    html = (
        (folder / "panel448.html.in")
        .read_text()
        .replace(
            "__BUNDLE__", json.dumps(bundle, allow_nan=False, separators=(",", ":"))
        )
    )
    (folder / "Capilar448.html").write_text(html)


if __name__ == "__main__":
    build()
