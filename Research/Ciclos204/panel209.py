"""El visor contiene todas las parejas de frontera y resultados agregados."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def data(name):
    return json.loads((ROOT / (name + ".json")).read_text())


def curves(row):
    output = {}
    if "forecast" in row:
        output["red"] = [round(1 - d, 6) for d in row["optical"]]
        value = 0
        output["prefix"] = []
        for i in range(38):
            value += sum(z[i] for z in row["forecast"]) / 4
            output["prefix"].append(round(value, 6))
    return dict(
        c=output,
        band=[[round(1 - v[2], 5), round(1 - v[0], 5)] for v in row.get("band", [])],
        T=row["T"],
        date=(row["208"] or {}).get("t90"),
    )


def main():
    r = data("Resultado")
    records = [curves(row) for row in data("Frontera")]
    d = dict(
        sets=r["sets"],
        tail=r["diagnostic"]["tail"],
        promote=r["promote"],
        arms=r["groups"],
        matched=r["matched"],
        rows=records,
        stages=data("Cuantizacion")["report"],
        pixels=data("Huella")["summary"],
        rank=data("Cierres")["report"],
    )
    text = (
        (ROOT / "Panel.in.html")
        .read_text()
        .replace("__DATA__", json.dumps(d, separators=(",", ":"), allow_nan=False))
    )
    (ROOT / "Panel.html").write_text(text)


if __name__ == "__main__":
    main()
