"""Comparación autónoma de las dos pruebas, sin combinar denominadores."""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def compact(report, extra):
    names = {
        "376": "anterior",
        "430": "prev430",
        "436": "primario" if extra else "final",
    }
    if extra:
        names["436R"] = "final"
    tables = {}
    for group in ("both", "examen", "replica"):
        v = report[group]
        tables[group] = {}
        for key in ("target", "fast", "six", "seven", "late"):
            values = {}
            for label, k in names.items():
                row = v[key][k]
                allrows = v["all"][k]
                values[label] = [
                    row["n"],
                    row["valid"] if key != "late" else row["answer"],
                    row["useful"],
                    row["mae"] if key != "late" else None,
                    allrows["controlFP"],
                    allrows["under"],
                    allrows["useful"],
                ]
            tables[group][key] = values
    return tables


def main():
    studies = [
        compact(
            json.loads((HERE / ("Resultados436" + suffix + ".json")).read_text()),
            bool(suffix),
        )
        for suffix in ("", "R")
    ]
    layout = (HERE / "comparar436.html.in").read_text()
    (HERE / "Comparar.html").write_text(
        layout.replace(
            "__RESULTS__", json.dumps(studies, allow_nan=False, separators=(",", ":"))
        )
    )


if __name__ == "__main__":
    main()
