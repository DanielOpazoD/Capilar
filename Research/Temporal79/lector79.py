"""Un solo video. Uso experimental local. Sin autorización para decisiones clínicas."""

import argparse
import json
from pathlib import Path
import torch
from conservar77 import LectorConservador77
from entrada78 import single
from inicio78 import onset
from inferir79 import HERE, load, predict
from perfiles79 import features
from experto79 import vote, accept


class Lector79(LectorConservador77):
    def __init__(self):
        super().__init__()
        from examen79 import verify

        verify()
        self.nets79 = load()
        self.rule79 = json.loads((HERE / "Politica.json").read_text())
        self.enabled = False

    def muestra(self, path, t, x, *, previo=None):
        row = super().muestra(path, t, x, previo=previo)
        prior = row["event"]
        row.update(previous77=prior, possibleMotion=None)
        if prior:
            row["reason79"] = "heredada"
            return row
        signal = single(path, row)
        if signal is None:
            row.update(reason79="sin perfil", possibleMotion=onset(t, x))
            return row
        data = signal[None]
        p = predict(self.nets79, data)
        z = vote(features(data, p), p)[0]
        event, why = accept(prior, row["quality74"], z, self.rule79)
        row.update(reason79=why, event=event, extra=event)
        return row


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Laboratorio Capilar 79. Sin validación clínica."
    )
    parser.add_argument("videos", nargs="+", type=Path)
    args = parser.parse_args()
    torch.set_num_threads(1)
    reader = Lector79()
    for i, path in enumerate(args.videos, 1):
        out = dict(toma=i, experimental=True, t90=None)
        try:
            if not path.is_file():
                raise ValueError("Archivo ausente")
            row = reader.analizar(path)
            if row.get("points") is not None:
                from detalle79 import check

                info = check(path, row)
                if info is not None:
                    out["diagnosticoRojoExperimental"] = info
            if row["event"]:
                out.update(t90=row["event"]["t90"])
            out.update(motivo=row["reason79"], duracion=row["duration77"])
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
