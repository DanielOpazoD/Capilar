"""El visor contiene todas las parejas de transferencia y resultados agregados."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def data(name):
    return json.loads((ROOT / (name + ".json")).read_text())


def curves(row):
    output = {}
    if "predictions" in row:
        a = row["predictions"]
        output["red"] = [sum(arr[i] for arr in a) / 4 for i in range(38)]
    if "hzPrefix" in row:
        output["prefix"] = row["hzPrefix"][:38]
    for k in list(output):
        acc = 0
        values = []
        for v in output[k]:
            acc += v
            values.append(round(min(1, acc), 6))
        output[k] = values
    return dict(
        c=output,
        T=row["T"],
        date=(row["202"] or {}).get("t90"),
        prefix=(row["prefijo"] or {}).get("t90"),
        law=row["law"],
    )


def main():
    r = data("Resultado")
    records = [curves(row) for row in data("Transferencia")]
    d = dict(
        sets=r["sets"],
        promote=r["promote"],
        arms=r["groups"],
        matched=r["matched"],
        experimental=r["experimental"],
        rows=records,
    )
    text = (
        (ROOT / "Panel.in.html")
        .read_text()
        .replace("__DATA__", json.dumps(d, separators=(",", ":"), allow_nan=False))
    )
    (ROOT / "Panel.html").write_text(text)


if __name__ == "__main__":
    main()
