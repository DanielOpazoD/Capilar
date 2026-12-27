"""Research-only, preserves any earlier measurement. Motion hints are not T90 readings."""

import argparse
import json
from pathlib import Path
import torch
from conservar77 import LectorConservador77
from entrada78 import single
from inicio78 import onset
from inferir78 import HERE, predict, load
from puerta78 import proposals, design, accept


class Lector78(LectorConservador77):
    def __init__(self):
        super().__init__()
        from examen78 import verify

        verify()
        self.models78 = load()
        self.rule78 = json.loads((HERE / "Politica.json").read_text())
        self.enabled = False

    def muestra(self, path, t, x, *, previo=None):
        row = super().muestra(path, t, x, previo=previo)
        old = row["event"]
        row.update(previous77=old, possibleMotion=None)
        if old:
            row["reason78"] = "cifra conservada"
            return row
        data = single(path, row)
        if data is None:
            row.update(reason78=row["reason77"], possibleMotion=onset(t, x))
            return row
        p = predict(self.models78, data[None])
        v = proposals(design(data[None], p), p)[0]
        event = accept(old, row["quality74"], v, bool(row["profile74"]), self.rule78)
        row.update(
            event=event,
            extra=event,
            reason78="nueva lectura" if event else "sin evidencia suficiente",
        )
        return row


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Laboratorio Capilar 78. Sin validación clínica."
    )
    parser.add_argument("videos", nargs="+", type=Path)
    args = parser.parse_args()
    torch.set_num_threads(1)
    reader = Lector78()
    for i, path in enumerate(args.videos, 1):
        out = dict(toma=i, experimental=True, t90=None)
        try:
            if not path.is_file():
                raise ValueError("Archivo ausente")
            row = reader.analizar(path)
            if row["event"]:
                out.update(t90=row["event"]["t90"])
            out.update(motivo=row["reason78"], duracion=row["duration77"])
            if row["possibleMotion"] is not None:
                out.update(
                    movimientoCandidato=row["possibleMotion"],
                    aviso="Se detectó movimiento sin confirmación de la maniobra.",
                )
            if row["duration77"] < 9.90:
                out["captura"] = (
                    "Toma demasiado corta. Para la cadena completa, incluir reposo inicial y diez segundos tras la retirada."
                )
        except ValueError as exc:
            out.update(motivo=str(exc))
        print(json.dumps(out, ensure_ascii=False, allow_nan=False))
