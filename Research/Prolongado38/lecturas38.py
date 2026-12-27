"""Cruzar las lecturas a posteriori con la referencia de cada corte."""
import json
import sys
import time
import numpy as np
import torch

from comparador38 import paired
from banco38 import ROOT
from banco37 import stream as old_stream
from combinar37 import read as old_scores
from politica37 import policy,decision
from inferir38 import clocks


def cases(bank):
    if bank in ('ajuste','examen','reto'):
        for meta,before,_,x in paired(bank):
            yield meta,before,x
    elif bank in ('dev37','examen37'):
        name = 'desarrollo' if bank=='dev37' else 'examen'
        for (r,q,z),(meta,x) in zip(old_scores(name),old_stream(name),strict=True):
            assert r==meta
            before = decision(q,z,policy())
            # La regresión histórica conserva el soporte original de 21,25 s.
            if 'final' in before:
                x = np.pad(x,((0,70),(0,0)))
            yield r,before,x
    else:
        raise ValueError(bank)


def collect(bank,**kwargs):
    rows,inputs,targets = [],[],[]
    def flush():
        if inputs:
            for r,z in zip(targets,clocks(np.stack(inputs),**kwargs),strict=True):
                r['views'] = z
            inputs.clear()
            targets.clear()
    for r,b,x in cases(bank):
        row = dict(meta=r,baseline=b,views={})
        if 'final' in b:
            inputs.append(x)
            targets.append(row)
        rows.append(row)
        if len(inputs)==48:
            flush()
    flush()
    return rows


def save(bank):
    if bank not in ('ajuste','dev37'):
        from politica38 import policy as configured
        configured()
    target = ROOT/(bank+'-vistas.jsonl')
    start = time.monotonic()
    data = collect(bank)
    with target.with_suffix('.part').open('w') as f:
        for row in data:
            print(json.dumps(row,allow_nan=False),file=f)
    target.with_suffix('.part').replace(target)
    print(bank,len(data),round(time.monotonic()-start,2),flush=True)


def read(bank):
    with (ROOT/(bank+'-vistas.jsonl')).open() as f:
        for line in f:
            row = json.loads(line)
            yield row['meta'],row['baseline'],row['views']


if __name__=='__main__':
    torch.set_num_threads(1)
    for name in sys.argv[1:]:
        save(name)
