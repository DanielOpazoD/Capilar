"""Lector experimental de un archivo local. Sin transferencias."""

import json
from pathlib import Path

import torch

from banco81 import compact
from datos81 import agree, load80, oldvote
from previo80 import sense
from inferir81 import load, predict
from politica81 import decide, policy
from selector81 import votes, weights
from sellar81 import verify
from tejido81 import physical


class Lector81:
    def __init__(self):
        verify()
        torch.set_num_threads(1)
        self.previous = load80()
        self.models = load()

    def analizar(self, path):
        path = Path(path)
        if not path.is_file():
            raise ValueError("Archivo ausente")
        row, x = sense(path)
        old = row["event"]
        if x is None:
            return dict(
                event=old,
                base=old,
                reason="conservada" if old else "sin perfil",
                advantage=None,
            )
        start = row["seg"]["start"]
        z = oldvote(self.previous, x[None])
        base = agree(old, start, z[0, :4])
        u = compact(x[None])
        p, e = predict(self.models, u)
        v = votes(z, p, e, physical(u), weights())[0]
        result, why = decide(base, start, v, policy())
        return dict(event=result, base=base, reason=why, advantage=float(v[8]))


if __name__ == "__main__":
    import argparse

    a = argparse.ArgumentParser(
        description="Capilar 81, investigación sin validación clínica"
    )
    a.add_argument("videos", nargs="+")
    args = a.parse_args()
    reader = Lector81()
    for i, movie in enumerate(args.videos, 1):
        try:
            r = reader.analizar(movie)
            e = r["event"] or {}
            v = dict(
                t90=e.get("t90"),
                retirada=e.get("onset"),
                emision=e.get("at"),
                motivo=r["reason"],
            )
        except ValueError as exc:
            v = dict(t90=None, motivo=str(exc))
        print(
            json.dumps(
                dict(toma=i, experimental=True, **v),
                allow_nan=False,
                ensure_ascii=False,
            )
        )
