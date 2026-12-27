"""Usar el protocolo 269 de recodificación y artefacto tardío en los dos bancos 275."""

import csv
import io
import sys
from pathlib import Path

from prefijos import get, write
from visibilidad269 import artifacts, replay, summary

HERE = Path(__file__).resolve().parent
HOME = HERE.parents[2] / "build/ciclos270"


def compression():
    checks = get(HERE / "Divergencias.json")
    output = {}
    selected_rows = []
    for group, base, source in [
        ("primary", HOME, "Gemelos275.csv"),
        ("confirmation", HOME / "confirmacion", "GemelosConfirmacion.csv"),
    ]:
        with (HERE / source).open() as file:
            rows = list(csv.DictReader(file))
        sample = replay(rows, base / "banco")
        assert len(sample) == checks[group]["all"]["pixel"]["at"]["0.0"]["stillEqual"]
        output[group] = {
            "eligible": len(rows),
            "all": summary(sample),
            "actual89to90": summary([r for r in sample if r["maxOnGrid"] >= 0.89]),
            "contrastBase": summary([r for r in sample if r["contrast"] == "base"]),
            "contrastHigh": summary([r for r in sample if r["contrast"] == "alto"]),
            "stressClean": summary(
                [r for r in sample if r["group"] == "estres" and r["arm"] == "limpio"]
            ),
        }
        selected_rows.extend({"bank": group, **r} for r in sample)
    if selected_rows:
        text = io.StringIO()
        writer = csv.DictWriter(
            text, fieldnames=list(selected_rows[0]), lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(selected_rows)
        path = HERE / "Compresion.csv"
        if path.exists():
            assert path.read_text() == text.getvalue()
        else:
            path.write_text(text.getvalue())
    write(HERE / "Compresion.json", output)


if __name__ == "__main__":
    assert __debug__
    if "--solo-artefactos" not in sys.argv:
        compression()
    write(HERE / "Artefactos.json", artifacts(HOME))
