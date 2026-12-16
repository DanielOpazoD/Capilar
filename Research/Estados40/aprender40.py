"""Series reservadas a la formación, ninguna de los exámenes."""
from concurrent.futures import ProcessPoolExecutor
import json
import os
import sys
import time
import torch
import numpy as np
from banco38 import hands,ROOT as OLD
from banco39 import frames as historical,ROOT as LAST,seeds
from banco40 import ROOT,SETS,render,frames
from observar38 import AXIS,decode,observe
from inferir37 import initial_frame
from extraer40 import store

TRAIN = ('curso','formar','escuela')


def collect(job):
    torch.set_num_threads(1)
    name,seed = job
    if name=='escuela':
        items = render(name,seed)
        folder = ROOT/name/'clips'
    elif name=='formar':
        items = json.loads((LAST/name/f'{seed}.json').read_text())
        folder = LAST/name/'clips'
    else:
        raise ValueError(name)
    for spec in items:
        dest = ROOT/name/'vistas'/(spec['key']+'.npz')
        if dest.is_file():
            continue
        path = folder/(spec['key']+'.mp4')
        t,im,precise = decode(path)
        rest = initial_frame(path)
        # Una extracción larga para crear múltiples vistas de formación.
        # Dos reintentos más cortos cuando el seguimiento completo no está disponible.
        for at in (40,25,16):
            n = np.searchsorted(t,at+1.e-7,side='right')
            m,x = observe(t[:n],im[:n],precise[:n])
            if x is not None:
                break
        store(dest,[m],[x] if x is not None else [],rest,{})


def inputs(name):
    if name not in TRAIN:
        raise ValueError(name)
    if name=='curso':
        for specs,records,items in hands('curso'):
            it = iter(items)
            for spec,m in zip(specs,records,strict=True):
                if m['reason']:
                    continue
                assert spec['key']==m['key']
                yield spec,m,next(it),initial_frame(OLD/name/'clips'/(spec['key']+'.mp4'))
            assert next(it,None) is None
    else:
        specs = frames(name) if name=='escuela' else historical(name)
        for spec in specs:
            path = ROOT/name/'vistas'/(spec['key']+'.npz')
            with np.load(path,allow_pickle=False) as f:
                m = json.loads(str(f['history']))[0]
                if not m['reason']:
                    yield spec,m,f['x'][0],f['rest']


if __name__=='__main__':
    with ProcessPoolExecutor(int(os.getenv('NCPU','4'))) as pool:
        for name in sys.argv[1:]:
            assert name in ('escuela','formar')
            (ROOT/name/'vistas').mkdir(exist_ok=True,parents=True)
            if name=='escuela':
                (ROOT/name/'clips').mkdir(exist_ok=True)
            families = seeds(name) if name=='formar' else SETS[name]
            start = time.monotonic()
            for i,_ in enumerate(pool.map(collect,[(name,seed) for seed in families]),1):
                if i%20==0 or i==len(families):
                    print(name,i,len(families),round(time.monotonic()-start,1),flush=True)
