"""Generador del panel portátil. Solo requiere Python estándar y los resultados sintéticos."""

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def build():
    data = {}
    for k, n in [
        ("report", "Resultados346"),
        ("samples", "Curvas346"),
        ("audit", "Auditoria344"),
        ("contrasts", "Contrastes346"),
        ("risk", "Control8"),
    ]:
        data[k] = json.loads((ROOT / f"{n}.json").read_text())
    with (ROOT / "Examen346.csv").open() as f:
        data["movies"] = [
            {
                k: r[k]
                for k in (
                    "key",
                    "family",
                    "case",
                    "light",
                    "glove",
                    "seed",
                    "T",
                    "limit",
                    "base_t",
                    "base_side",
                    "base_at",
                    "start",
                    "estricto_at",
                    "amplio_at",
                    "net_score",
                    "fecha_t",
                    "fecha_at",
                    "fecha_side",
                    "estricto_t",
                    "amplio_t",
                )
            }
            for r in csv.DictReader(f)
        ]
    raw = json.dumps(
        data, ensure_ascii=False, allow_nan=False, separators=(",", ":")
    ).replace("<", "\\u003c")
    page = (ROOT / "panel.html.in").read_text().replace("__DATA__", raw)
    (ROOT / "Capilar346.html").write_text(page)


if __name__ == "__main__":
    build()
