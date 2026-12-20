"""Adaptación de los estratos de remuestreo tras el fallo de la tabla de réplica."""

import json
from pathlib import Path
from replica83 import analyze as sealed

HERE = Path(__file__).resolve().parent


def analyze(rows):
    # No cambia decisiones ni asignaciones de películas. Los dos nombres sirven solo
    # como claves del generador de remuestreo de pares82, por cámara de la réplica.
    assert {r["camera"] for r in rows} == {"examen", "replica"}
    return sealed(
        [
            dict(r, arm={"examen": "prueba", "replica": "testigo"}[r["camera"]])
            for r in rows
        ]
    )


if __name__ == "__main__":
    data = analyze(json.loads((HERE / "Lentos.json").read_text()))
    (HERE / "Replica.json").write_text(
        json.dumps(data, indent=1, allow_nan=False) + "\n"
    )
    print(data["passes"], data["all"]["82B"], data["all"]["83"])
