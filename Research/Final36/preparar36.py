"""Reconstruir el seguimiento desde la retirada para cada duración del mismo MP4."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
import os
import sys
import time
import numpy as np
import torch
from escenarios36 import seeds,load,ROOT,LABELS
from observar36 import observe,decode


def count(r,k):
    return int(round(r['fps']*r['start']))+r['stops'][k]+1


def one(job):
    torch.set_num_threads(1)
    bank,r=job
    src=ROOT/bank/'clips'/(r['key']+'.mp4')
    target=ROOT/bank/'datos'/(r['key']+'.npz')
    if target.exists():
        return
    if sha256(src.read_bytes()).hexdigest()!=r['sha256']:
        raise ValueError('Cambió el MP4')
    t,im,precise=decode(src)
    if np.max(abs(t-np.arange(len(t))/r['fps']))>.001:
        raise ValueError('Reloj irregular en el simulador')
    records=[]
    arrays={}
    for label in LABELS:
        n=count(r,label)
        if n>len(t):
            meta=dict(reason='límite 40 s')
        else:
            # Cortar antes del movimiento, la segmentación, el registro y el filtrado.
            meta,x=observe(t[:n],im[:n],precise[:n])
            if x is not None:
                arrays[label]=x
        records.append(dict(label=label,count=n,**meta))
    with target.with_suffix('.part').open('wb') as f:
        np.savez(f,matrices=np.stack(list(arrays.values())) if arrays else np.empty((0,106,265),'f'),
                 records=json.dumps(records,allow_nan=False),digest=r['sha256'])
    target.with_suffix('.part').replace(target)


def run(bank):
    start=time.monotonic()
    (ROOT/bank/'datos').mkdir(exist_ok=True,parents=True)
    remaining=list(seeds(bank))
    with ProcessPoolExecutor(int(os.getenv('NCPU','7'))) as pool:
        while remaining:
            ready=[s for s in remaining if (ROOT/bank/f'{s}.json').is_file()]
            if not ready:
                if time.monotonic()-start>3600:
                    raise TimeoutError(bank)
                time.sleep(2.)
                continue
            ready=ready[:12]
            jobs=[(bank,r) for seed in ready for r in load(bank,seed)]
            list(pool.map(one,jobs))
            remaining=[s for s in remaining if s not in ready]
            print(bank,len(seeds(bank))-len(remaining),round(time.monotonic()-start,2),flush=True)


if __name__=='__main__':
    for bank in sys.argv[1:]:
        run(bank)
