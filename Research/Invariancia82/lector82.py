"""Medición autónoma retrospectiva en investigación. No conserva ni envía la grabación."""

import argparse
import json
from pathlib import Path
import torch
from previo80 import sense
from datos82 import from_video
from inferir82 import predict, load
from selector82 import votes, weights
from politica82 import policy, decide
from sellar82 import verify


class Lector82:
    def __init__(self):
        verify()
        torch.set_num_threads(1)
        self.nets = load()

    def analizar(self, path):
        path = Path(path)
        if not path.is_file():
            raise ValueError("Archivo ausente")
        row, full = sense(path)
        if full is None:
            return dict(base=row["event"], event=row["event"], reason="sin perfil")
        r = dict(idx=0, prior=row["event"], onset=float(row["seg"]["start"]))
        x, z, old, phys = from_video([r], full[None])
        v = votes(z, old, phys, predict(self.nets, x), weights())[0]
        event, reason = decide(r["base"], r["onset"], v, policy())
        return dict(base=r["base"], event=event, reason=reason)


if __name__ == "__main__":
    a = argparse.ArgumentParser(description="Capilar 82, solo para investigación")
    a.add_argument("archivos", nargs="+")
    reader = Lector82()
    for i, path in enumerate(a.parse_args().archivos, 1):
        try:
            r = reader.analizar(path)
            e = r["event"] or {}
            print(
                json.dumps(
                    dict(
                        toma=i,
                        experimental=True,
                        t90=e.get("t90"),
                        retirada=e.get("onset"),
                        emision=e.get("at"),
                        motivo=r["reason"],
                    ),
                    ensure_ascii=False,
                    allow_nan=False,
                )
            )
        except ValueError as ex:
            print(
                json.dumps(
                    dict(toma=i, experimental=True, t90=None, motivo=str(ex)),
                    ensure_ascii=False,
                )
            )
