"""Página autocontenida. Las ilustraciones se eligen tras puntuar y no reemplazan el banco."""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def panel():
    cases = (HERE / "Ejemplos556.json").read_text()
    tables = json.loads((HERE / "Resultados556.json").read_text())["tablas"]
    summary = {
        k: [row["aciertos"], row["visibles"], row["mae"], row["fp"], row["controles"]]
        for k, row in tables["todos"]["corto"].items()
        if k in {"544", "550", "556"}
    }
    comparison = json.loads((HERE / "Replica556.json").read_text())
    fixed = {
        k: [
            row["aciertos"],
            comparison["conjunto"]["visibles"],
            row["mae"],
            row["fp"],
            comparison["conjunto"]["controles"],
        ]
        for k, row in comparison["conjunto"].items()
        if k in {"544", "556", "556R"}
    }
    text = (
        (HERE / "plantilla556.html")
        .read_text()
        .replace("__EJEMPLOS__", cases.strip())
        .replace("__SERIES__", json.dumps(summary))
        .replace("__FIJO__", json.dumps(fixed))
    )
    (HERE / "Capilar556.html").write_text(text)


if __name__ == "__main__":
    panel()
