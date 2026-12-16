"""Proyectar únicamente el prefijo. No exponer al lector el tipo, la mano ni el futuro de la escena."""
from concurrent.futures import ProcessPoolExecutor
import json
import os
from pathlib import Path
import sys
import time
import numpy as np
import torch
from preparar43 import groups,DEV,CAL,TEST
from banco43 import ROOT,AXIS,save
from red43 import infer,digests

HISTORY = DEV+CAL+TEST+('piloto',)


def map_grid(seq,grids):
    pred = infer(grids)
    it = iter(zip(grids,pred,strict=True))
    levels = []
    for x in seq:
        if x['m']['reason']:
            continue
        grid,obs = next(it)
        levels.append(np.column_stack((grid[:,-1],obs)))
    assert next(it,None) is None
    return np.array(levels,dtype='f')


def task(name):
    torch.set_num_threads(1)
    out = ROOT/'niveles'/name
    out.mkdir(parents=True,exist_ok=True)
    start = time.monotonic()
    rows = []
    for r,seq,path in groups(name):
        target = out/(r['key']+'.npz')
        if not target.exists():
            with np.load(path,allow_pickle=False) as z:
                levels = map_grid(seq,z['x'])
            with target.with_suffix('.part').open('wb') as f:
                np.savez(f,seq=json.dumps(seq,allow_nan=False),levels=levels)
            target.with_suffix('.part').replace(target)
        rows.append(r)
    save(out/'escenas.json',rows)
    print(name,len(rows),round(time.monotonic()-start,1),flush=True)


def data(name):
    base = ROOT/'niveles'
    if json.loads((base/'pesos.json').read_text())!=digests():
        raise ValueError('Pesos distintos de los evaluados')
    folder = base/name
    for r in json.loads((folder/'escenas.json').read_text()):
        with np.load(folder/(r['key']+'.npz'),allow_pickle=False) as z:
            seq = json.loads(str(z['seq']))
            patches = iter(z['levels'])
            for x in seq:
                if not x['m']['reason']:
                    x['levels'] = next(patches)
            assert next(patches,None) is None
        yield r,seq


if __name__=='__main__':
    dest = ROOT/'niveles'/'pesos.json'
    dest.parent.mkdir(exist_ok=True,parents=True)
    if not dest.exists():
        save(dest,digests())
    assert digests()==json.loads(dest.read_text())
    names = sys.argv[1:]
    if not names:
        names = HISTORY
    assert all(n in HISTORY+('examen43',) for n in names)
    with ProcessPoolExecutor(int(os.getenv('NCPU','4'))) as pool:
        list(pool.map(task,names))
