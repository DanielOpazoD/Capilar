"""Interfaz experimental. Solo la toma local, sin consultas al banco ni al simulador."""

import argparse
import json
from pathlib import Path
import torch
from previo80 import sense
from datos83 import prepare
from datos82 import from_video
from inferir83 import load
from lector83 import measure
from sellar83 import verify
from datos import ROOT, read, scene
from motor import run, observations


class Reader:
    def __init__(self, k=None):
        verify()
        torch.set_num_threads(1)
        self.k = k if k is not None else read(ROOT / "r89/Cierre.json")["champion"]
        self.nets = load()

    def analyze(self, path):
        row, full = sense(Path(path))
        if full is None:
            return dict(
                origin=row["event"],
                anchor=row["event"],
                event=row["event"],
                reason=row.get("reason") or "sin perfil",
            )
        r = dict(idx=0, prior=row["event"], onset=float(row["seg"]["start"]))
        rr, x, v = prepare([r], *from_video([r], full[None]))
        out, _ = measure(rr, x, v, self.nets, True)
        r.update(origin=r["base"], anchor=r["event"])
        a = observations(rr, scene(x, out, v), v, x)
        result, reasons = run(self.k, a)
        return dict(
            origin=r["origin"], anchor=r["anchor"], event=result[0], reason=reasons[0]
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="T90 experimental. Sin validación clínica."
    )
    parser.add_argument("videos", nargs="+", type=Path)
    parser.add_argument("--ciclo", type=int, choices=(82, 84, 85, 86, 87, 88))
    args = parser.parse_args()
    reader = Reader(args.ciclo)
    for j, f in enumerate(args.videos):
        a = reader.analyze(f)
        print(
            json.dumps(
                dict(
                    toma=j + 1,
                    ciclo="82B" if reader.k == 82 else reader.k,
                    experimental=True,
                    T90=(a["event"] or {}).get("t90"),
                    motivo=a["reason"],
                ),
                ensure_ascii=False,
            )
        )
