"""Resumen interactivo de la confirmación 629, solo con resultados simulados."""

import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1] / "build/ciclos623"
DEST = HERE / "Capilar629.html"
MODELS = ("621", "626S", "628A", "628B", "629")
BANKS = ("normal", "adaptada", "general629", "par629", "swift629", "luz629", "tono629")
RANGES = ("todas", "rapidas", "medias", "lentas", "limite")


def render(work=WORK, dest=DEST):
    work = Path(work)
    report = json.loads((work / "Resultados629.json").read_text())
    decision = json.loads((work / "Decision629.json").read_text())
    # La decisión está congelada fuera del visor. Ningún filtro elige un lector.
    winner = decision.get("lector")
    if winner not in MODELS:
        raise ValueError("El lector elegido no está entre los cinco candidatos")
    data = {}
    for bank in BANKS:
        available = report[bank]["modelos"]
        if not set(MODELS).issubset(available):
            raise ValueError(f"Faltan candidatos en {bank}")
        data[bank] = {k: available[k] for k in MODELS}
        base = available["621"]
        for k, row in data[bank].items():
            if any(
                row[key] != base[key]
                for key in ("secuencias", "familias", "controles", "tardios")
            ):
                raise ValueError(f"Denominadores incompatibles en {bank}, lector {k}")
            for key in RANGES:
                t = row["tramos"][key]
                if (
                    t["n"] != base["tramos"][key]["n"]
                    or not 0 <= t["estricto"] <= t["cifras"] <= t["n"]
                ):
                    raise ValueError(f"Tramo incoherente en {bank}, lector {k}, {key}")
    payload = json.dumps(
        [{"lector": winner}, data, MODELS], allow_nan=False, separators=(",", ":")
    )
    template = (HERE / "panel629.html.in").read_text()
    if template.count("/*DATOS*/") != 1:
        raise ValueError("Marcador de datos inválido")
    Path(dest).write_text(
        template.replace("/*DATOS*/", payload.replace("<", r"\u003c"))
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--directorio", type=Path, default=WORK)
    cli.add_argument("--salida", type=Path, default=DEST)
    args = cli.parse_args()
    render(work=args.directorio, dest=args.salida)
