"""Prueba suplementaria de dos fases, posterior al examen, sin cambiar ningún peso."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json
import sys

import numpy as np
import banco29
import observar26

NAME='colas29'
CONFIG=(29301,120,8)


def register():
    banco29.SETS[NAME]=CONFIG
    banco29.register()


def design():
    register()
    rng=np.random.default_rng(CONFIG[0]+71)
    for r in banco29.design(NAME):
        if r['slot']==0:
            continue
        if r['variant']=='base1':
            a=float(rng.uniform(.35,.76))
            k=float(rng.uniform(3.35,6.9))
        yield dict(r,curve='variable',fraction=a,fast=k)


def generate(g):
    folder=g/NAME/'clips'
    folder.mkdir(exist_ok=False,parents=True)
    jobs={}
    for r in design():
        jobs.setdefault(r['group'],[]).append(r)
    with ProcessPoolExecutor(8) as pool,(folder.parent/'truth.jsonl').open('x') as f:
        for pack in pool.map(banco29.render,((folder,group) for group in jobs.values())):
            for row in pack:
                print(json.dumps(row),file=f,flush=True)
    print('Variaciones de dos fases generadas',flush=True)


def measure(g,h):
    import torch
    from preparar29 import run
    from cola29 import batch
    from leer29 import READERS,batch as predict
    from calibrar29 import infer
    torch.set_num_threads(2)
    run(g,h,NAME)
    batch(g,NAME)
    for k in READERS:
        predict(g,NAME,k)
    infer(g,NAME)


if __name__=='__main__':
    register()
    g,h=map(Path,sys.argv[1:3])
    mode=sys.argv[3]
    if mode=='video':
        generate(g)
    elif mode in ('cache','seguir'):
        observar26.collect(g,h.parent/'r24',NAME,CONFIG[1]*CONFIG[2],mode=='seguir')
    elif mode=='leer':
        measure(g,h)
    else:
        raise ValueError(mode)
