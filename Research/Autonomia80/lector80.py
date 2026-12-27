"""Un solo MP4 o MOV vertical. Vía experimental retrospectiva."""

import argparse
import json
from pathlib import Path

from capas80 import appearance
from experto80 import accept, propose
from inferir80 import HERE, load, predict
from previo80 import sense


class Lector80:
    def __init__(self):
        from examen80 import verify

        verify()
        self.nets = load()
        self.rule = json.loads((HERE / "Politica.json").read_text())

    def analizar(self, path):
        if not Path(path).is_file():
            raise ValueError("Archivo ausente")
        row, x = sense(path)
        old = row["event"]
        if x is None:
            return dict(event=old, reason=row["reason79"], dense=None)
        z = propose(predict(self.nets, x[None]), appearance(x[None]))[0]
        event, why = accept(row["seg"]["start"], z, self.rule)
        return dict(event=old or event, reason="lector 79" if old else why, dense=event)


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("video", type=Path, nargs="+")
    reader = Lector80()
    for i, path in enumerate(a.parse_args().video, 1):
        try:
            r = reader.analizar(path)
            e = r["event"] or {}
            out = dict(
                t90=e.get("t90"),
                retirada=e.get("onset"),
                emitido=e.get("at"),
                motivo=r["reason"],
            )
        except ValueError as err:
            out = dict(t90=None, motivo=str(err))
        print(
            json.dumps(
                dict(toma=i, experimental=True, **out),
                ensure_ascii=False,
                allow_nan=False,
            )
        )
