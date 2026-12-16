"""Examen nuevo para el testigo del contacto previo."""
from concurrent.futures import ProcessPoolExecutor
from functools import partial
import json
from pathlib import Path
import sys

import numpy as np
from banco32 import Hand,video


def group(seed,dest):
    h = Hand(seed)
    rng = np.random.default_rng(seed+920000)
    fps = int(rng.choice([20,24,30]))
    crf = int(rng.integers(16,28))
    T = rng.uniform(.95,9.5)
    shape = float(rng.choice([.78,1.,1.35,1.7,0.]))
    kinds = ['senuelo','senal','ambos'] if seed<=410400 else ['senuelo']
    return [video(dest,h,seed,i,k,h.index[0],T,shape,crf,fps) for i,k in enumerate(kinds)]


def create(work):
    for k in range(4):
        dest = work/f'previa{k}'
        (dest/'clips').mkdir(parents=True,exist_ok=True)
        first = 410001+500*k
        with ProcessPoolExecutor(10) as p,(dest/'truth.jsonl').open('x') as f:
            for i,rows in enumerate(p.map(partial(group,dest=dest),range(first,first+500)),1):
                for r in rows:
                    print(json.dumps(r,allow_nan=False),file=f,flush=True)
                if i%50==0:
                    print(k,i,flush=True)


if __name__=='__main__':
    create(Path(sys.argv[1]))
