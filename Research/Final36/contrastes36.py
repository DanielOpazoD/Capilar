"""Evaluar las ventanas secundarias y los ensayos muy lentos con el modelo ya fijado."""
import json
import sys
import numpy as np
import torch
from adicionales36 import ROOT,stream
from inferir36 import score
from politica36 import load


def write_batch(batch,f):
    use=[(r,x) for r,x in batch if x is not None]
    if use:
        v=score(np.stack([x for r,x in use]))
        for j,(r,_) in enumerate(use):
            r.update({k:float(x[j]) for k,x in v.items()})
            # En estos cortes adicionales la observación es siempre menor de 21,25 s.
            if r['end']>=21.25:
                raise ValueError('Falta comparar con 35 en un prefijo admisible')
    for r,_ in batch:
        print(json.dumps(r,allow_nan=False),file=f)
    batch.clear()


def run(kind):
    load()
    target=ROOT/(kind+'.jsonl')
    batch=[]
    with target.with_suffix('.part').open('w') as f:
        for r,x in stream(kind):
            batch.append((r,x))
            if len(batch)==96:
                write_batch(batch,f)
        write_batch(batch,f)
    target.with_suffix('.part').replace(target)
    print(kind,'listo',flush=True)


if __name__=='__main__':
    torch.set_num_threads(1)
    for b in sys.argv[1:]:
        run(b)
