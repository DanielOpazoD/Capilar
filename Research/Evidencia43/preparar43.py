"""Recalcular solo las rejillas que la ronda 42 no almacenó y emparejar los lectores congelados."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
import os
import sys
import time
import numpy as np
import torch
from observar38 import observe
from banco43 import ROOT,read_grid,AXIS,records
from banco42 import ROOT as PILOT,records as held
from referencia41 import source,DEV,CAL,TEST
from registros41 import bank
from observar39 import save


def restore(r):
    torch.set_num_threads(1)
    dest = ROOT/'piloto'/(r['key']+'.npz')
    if dest.exists():
        return
    p,t,im,raw = read_grid(PILOT,r)
    seq = json.loads((PILOT/'observaciones'/(r['key']+'.json')).read_text())
    grids = []
    for v in seq:
        if v['m']['reason']:
            continue
        n = np.searchsorted(t,v['m']['tick']+1.e-7,side='right')
        m,x = observe(t[:n],im[:n],raw[:n])
        assert dict(m,tick=v['m']['tick'])==v['m']
        grids.append(x)
    with dest.with_suffix('.part').open('wb') as f:
        np.savez(f,x=np.stack(grids) if grids else np.empty((0,len(AXIS),265),'f'),
                 seq=json.dumps(seq,allow_nan=False))
    dest.with_suffix('.part').replace(dest)


def groups(name):
    if name in DEV+CAL+TEST:
        folder = source(name)[0]/'vistas'
        for r,seq,*_ in bank(name):
            yield r,seq,folder/(r['key']+'.npz')
    elif name in ('piloto','examen43'):
        folder = ROOT/'piloto' if name=='piloto' else ROOT/'examen/mallas'
        for r in (held() if name=='piloto' else records('examen')):
            p = folder/(r['key']+'.npz')
            with np.load(p,allow_pickle=False) as a:
                seq = json.loads(str(a['seq']))
            yield r,seq,p
    else:
        raise ValueError(name)


if __name__=='__main__':
    (ROOT/'piloto').mkdir(exist_ok=True)
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','5'))) as pool:
        for i,_ in enumerate(pool.map(restore,held()),1):
            if i%30==0:
                print(i,180,round(time.monotonic()-start,1),flush=True)
