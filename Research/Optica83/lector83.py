"""Investigación retrospectiva. La salida secuencial es un diagnóstico sobre el perfil."""

import argparse
import json
from pathlib import Path
import torch
from previo80 import sense
from datos83 import prepare
from datos82 import from_video
from inferir83 import load, predict
from politica83 import decide, early, policy, signals, weights
from sellar83 import verify


def measure(rows, x, v, nets, diagnostic=False):
    r = policy()
    result = predict(nets, x, optics=diagnostic)
    out = result[0] if diagnostic else result
    times, at = early(out, r)
    sig = signals(x, v, out, weights())
    for a in rows:
        i = a["idx"]
        q = None if i is None else tuple(z[i] for z in sig)
        a["event"], a["reason"] = decide(a["base"], a["onset"], q, r)
        a["online"] = None
        a["confidence"] = None if q is None else float(q[0][r["route"]])
        if i is not None and times[i] > 0:
            a["online"] = dict(
                t90=float(times[i]), onset=a["onset"], at=a["onset"] + float(at[i])
            )
    if diagnostic:
        return result


class Lector83:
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
            return dict(
                base=row["event"], event=row["event"], online=None, reason="sin perfil"
            )
        r = dict(idx=0, prior=row["event"], onset=float(row["seg"]["start"]))
        rr, x, v = prepare([r], *from_video([r], full[None]))
        measure(rr, x, v, self.nets)
        return r


if __name__ == "__main__":
    a = argparse.ArgumentParser(
        description="Capilar 83 experimental. No validado clínicamente."
    )
    a.add_argument("archivos", nargs="+")
    reader = Lector83()
    for i, p in enumerate(a.parse_args().archivos, 1):
        r = reader.analizar(p)
        print(
            json.dumps(
                dict(
                    toma=i,
                    experimental=True,
                    comparador=r["base"],
                    retrospectiva=r["event"],
                    primerAnuncioPerfil=r["online"],
                    motivo=r["reason"],
                ),
                ensure_ascii=False,
                allow_nan=False,
            )
        )
