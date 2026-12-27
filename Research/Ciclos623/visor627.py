"""Resumen autocontenido de la comparación final, sin material de grabaciones."""

import argparse
import json
from pathlib import Path

from seleccion627 import choose

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1] / "build/ciclos623"


def render(work=WORK, dest=HERE / "Capilar627.html"):
    report = json.loads((work / "Resultados627.json").read_text())
    verdict = json.loads((work / "Decision627.json").read_text())
    decision = choose(report)
    if decision != verdict:
        raise ValueError("La selección y las series difieren")
    data = {k: s["modelos"] for k, s in report.items()}
    payload = json.dumps([decision, data], allow_nan=False, separators=(",", ":"))
    template = (HERE / "panel627.html.in").read_text()
    dest.write_text(template.replace("/*DATOS*/", payload.replace("<", r"\u003c")))


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--salida", type=Path, default=HERE / "Capilar627.html")
    render(dest=cli.parse_args().salida)
