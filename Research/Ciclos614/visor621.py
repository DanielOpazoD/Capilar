"""Resumen autocontenido de la comparación final, sin material de grabaciones."""

import argparse
import json
from pathlib import Path

from comparar621 import choose

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1] / "build/ciclos614"


def render(work=WORK, dest=HERE / "Capilar621.html"):
    report = json.loads((work / "Resultados621.json").read_text())
    verdict = json.loads((work / "Decision621.json").read_text())
    decision = choose(report, verdict["retrospectiva"])
    if decision != verdict["decision"]:
        raise ValueError("La selección y las series difieren")
    data = {k: s["modelos"] for k, s in report.items()}
    payload = json.dumps([decision, data], allow_nan=False, separators=(",", ":"))
    template = (HERE / "panel621.html.in").read_text()
    dest.write_text(template.replace("/*DATOS*/", payload.replace("<", r"\u003c")))


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--salida", type=Path, default=HERE / "Capilar621.html")
    render(dest=cli.parse_args().salida)
