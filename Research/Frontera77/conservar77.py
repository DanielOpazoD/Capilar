"""Variante de investigación SoloAdmision. Uso local, sin transferencia de imágenes."""

import argparse
import json
from pathlib import Path
import torch
from lector77 import Lector77


def conservar(row):
    # Retain every field of the old result, including the original clock and uncertainty.
    return row["previous76"] if row["previous76"] is not None else row["event"]


class LectorConservador77(Lector77):
    def muestra(self, path, t, x, *, previo=None):
        row = super().muestra(path, t, x, previo=previo)
        row["full77"] = row["event"]
        row["event"] = conservar(row)
        if row["previous76"] is not None:
            row["reason77"] = "lectura anterior conservada"
        return row


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Relectura experimental de MP4/MOV verticales, sin validación clínica."
    )
    parser.add_argument("videos", nargs="+", type=Path)
    args = parser.parse_args()
    torch.set_num_threads(1)
    reader = LectorConservador77()
    for i, path in enumerate(args.videos, 1):
        output = dict(toma=i, experimental=True)
        try:
            if not path.is_file():
                raise ValueError("Archivo ausente")
            row = reader.analizar(path)
            e = row["event"]
            output.update(
                t90=e and e["t90"], motivo=row["reason77"], duracion=row["duration77"]
            )
            if not e and row["duration77"] < 9.9:
                output["captura"] = (
                    "La toma completa dura menos de los 9,90 s requeridos tras la retirada."
                )
        except ValueError as exc:
            output.update(t90=None, motivo=str(exc))
        print(json.dumps(output, ensure_ascii=False, allow_nan=False))
