#!/usr/bin/env python3
"""Analizar cotas alternativas sin recalibrar ni elegir un umbral."""
import argparse
import gzip
import json
from pathlib import Path

from auditar271 import HERE, evaluate, check, digest, require

TRIALS = ["estable12", "estable2", "movimiento", "deriva", "permuta", "relevo", "iguales", "plano"]


def sweep(bank):
    results = {}
    for mode in TRIALS:
        cases = []
        for bound, delay in ((0.,0),(.15,1000),(.5,4000),(1.,8000),(2.,16000),(4.,33000)):
            report = evaluate(mode,bank[mode],bound,delay)
            cases.append(dict(green=bound,extraUS=delay,order=report["consistency"],
                              windows=report["windows"],
                              sharedMin=round(report["changes"]["sharedMin"],7),
                              sharedMax=round(report["changes"]["sharedMax"],7)))
        results[mode] = cases
        print(mode, *[r["order"] for r in cases])
    return results


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--guardar",type=Path)
    args=p.parse_args()
    raw=(HERE/"Banco271.json.gz").read_bytes()
    require(digest(raw)==json.loads((HERE/"Resultados.json").read_bytes())["sha256"],"Integridad")
    out=sweep(json.loads(gzip.decompress(raw)))
    if args.guardar:
        args.guardar.write_text(json.dumps(out,indent=2,sort_keys=True)+"\n")
    else:
        check(out,json.loads((HERE/"Sensibilidad.json").read_bytes()))
