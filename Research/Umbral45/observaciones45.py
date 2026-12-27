"""Calcular las entradas antes de la decisión, sin modificar el reloj de 44."""
from concurrent.futures import ProcessPoolExecutor
import json
import os
import time
import sys
import numpy as np
import torch
from fuentes45 import clips,track,previous,SOURCES,ROOT
from banco45 import save
from red45 import digests
from evidencia45 import profiles,photo
from patron45 import augment
from ventanas44 import read as prior_window


def cached(name,r):
    bank = SOURCES[name]
    v = prior_window(bank.name,r)
    w = json.loads((bank/'reposo'/(r['key']+'.json')).read_text())
    return v,w


def job(item):
    name,r,folder = item
    dest = ROOT/folder/name/(r['key']+'.npz')
    if dest.exists():
        return
    torch.set_num_threads(1)
    q = track(name,r)
    p = photo(q)
    z = profiles(p,40.-1./r['fps'],folder)
    if folder!='piloto':
        augment(q,z,p)
    arrays = {k:v.pop('info') for k,v in z.items()}
    # El ancla se guarda también en caso de no disponer de la red breve.
    meta = dict(m=q['m'] if q else None,profiles=z)
    with dest.with_suffix('.part').open('wb') as f:
        np.savez(f,meta=json.dumps(meta,allow_nan=False),**arrays)
    dest.with_suffix('.part').replace(dest)


def load(dest):
    with np.load(dest,allow_pickle=False) as f:
        meta = json.loads(str(f['meta']))
        for k,v in meta['profiles'].items():
            v['info'] = f[k]
        return meta['m'],meta['profiles']


def rows(name,folder='modelos'):
    if name not in ('desarrollo','calibracion','breves'):
        raise ValueError(name)
    for label,r in clips(name):
        path = ROOT/folder/name/(r['key']+'.npz')
        m,z = load(path)
        w,v = cached(name,r)
        yield r,previous(name,r),w,v,m,z


if __name__=='__main__':
    folder = sys.argv[1]
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','3'))) as pool:
        for name in sys.argv[2:]:
            dest = ROOT/folder/name
            dest.mkdir(parents=True,exist_ok=True)
            seal = dest/'pesos.json'
            if not seal.exists():
                save(seal,digests(folder))
            assert digests(folder)==json.loads(seal.read_text())
            items = list(clips(name))
            for j,_ in enumerate(pool.map(job,((name,r,folder) for name,r in items)),1):
                if j%120==0 or j==len(items):
                    print(name,j,len(items),round(time.monotonic()-start,1),flush=True)
