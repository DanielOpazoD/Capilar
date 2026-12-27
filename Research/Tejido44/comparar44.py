"""Reproducir los dos motores previos sin cambiar su calendario o sus parámetros."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
import os
import sys
import time
import numpy as np
import torch
from banco43 import stream,initial_frame,decode,encode,AXIS,save
from mapas43 import map_grid
from incremento43 import increments
from entradas43 import add
from banco44 import IDS,ROOT,samples


def cached(t,small,raw,rest):
    pairs = list(stream(t,small,raw,rest))
    grids = [g for _,g in pairs if g is not None]
    grids = np.stack(grids) if grids else np.empty((0,len(AXIS),265),'f')
    seq = encode([row for row,g in pairs],grids,rest)
    it = iter(zip(grids,map_grid(seq,grids),increments(grids),strict=True))
    for x in seq:
        if x['m']['reason']:
            continue
        grid,levels,change = next(it)
        add(x,grid,levels)
        x['inc'] = [] if change is None else change.tolist()
        # Guardar para medir deriva entre visitas. No lo usa la política.
        valid = grid[:,-1]>.5
        center = np.log(grid[valid,:75].reshape(-1,25,3).clip(.025,.99))
        shaft = np.log(grid[valid,150:204].reshape(-1,18,3).clip(.025,.99))
        s = np.median(shaft[:,:,1]-shaft[:,:,0],1)
        c = np.median(center[:,:,1]-center[:,:,0],1)
        x['audit'] = np.column_stack((AXIS[valid]+x['m']['onset'],c,s)).astype('f').tolist()
    assert next(it,None) is None
    return seq


def prior(name,r):
    seq = json.loads((ROOT/name/'lectores'/(r['key']+'.json')).read_text())
    for x in seq:
        if 'inc' in x:
            x['inc'] = np.asarray(x['inc'],dtype='f').reshape(-1,4)
    return seq


def job(item):
    name,r = item
    torch.set_num_threads(1)
    base = ROOT/name
    path = base/'lectores'/(r['key']+'.json')
    if path.exists():
        return
    file = base/'clips'/(r['key']+'.mp4')
    assert sha256(file.read_bytes()).hexdigest()==r['sha256']
    save(path,cached(*decode(file),initial_frame(file)))


if __name__=='__main__':
    with ProcessPoolExecutor(int(os.getenv('NCPU','10'))) as pool:
        for name in sys.argv[1:]:
            folder = ROOT/name
            (folder/'lectores').mkdir(parents=True,exist_ok=True)
            start = time.monotonic()
            while len(list((folder/'manos').glob('*.json')))<len(IDS[name]):
                if time.monotonic()-start>1500:
                    raise TimeoutError(name)
                time.sleep(2)
            for i,_ in enumerate(pool.map(job,((name,r) for r in samples(name))),1):
                if i%36==0:
                    print(name,i,round(time.monotonic()-start,1),flush=True)
