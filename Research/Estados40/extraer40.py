"""Vistas ciegas, registro independiente por instante. No se lee la evaluación de 40."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
import os
import sys
import time
import numpy as np
import torch
from observar38 import decode,observe,AXIS
from prefijos39 import TICKS,prefixes
from inferir37 import initial_frame
from observar39 import save
from comparador39 import comparison,schedule
from medirB39 import reading
from escalasB39 import plausible,enrich
from banco40 import ROOT,SETS,render


def stream(t,small,precise,rest):
    for tick,m,x in prefixes(t,small,precise):
        row = reading(dict(m,tick=tick),x,rest)
        enrich(row,x,rest)
        yield row,x
        if plausible(row) and tick<39 and t[-1]+1.e-7>=tick+1:
            n = np.searchsorted(t,tick+1+1.e-7,side='right')
            m,x = observe(t[:n],small[:n],precise[:n])
            extra = reading(dict(m,tick=tick+1),x,rest)
            enrich(extra,x,rest)
            yield extra,x


def store(dest,history,grids,rest,cuts):
    with dest.with_suffix('.part').open('wb') as f:
        np.savez(f,history=json.dumps(history,allow_nan=False),rest=rest,
                 cuts=json.dumps(cuts,allow_nan=False),
                 x=np.stack(grids) if grids else np.empty((0,len(AXIS),265),'f'))
    dest.with_suffix('.part').replace(dest)


def extract(name,s):
    top = ROOT/name
    file = top/'vistas'/(s['key']+'.npz')
    if file.exists():
        return
    path = top/'clips'/(s['key']+'.mp4')
    assert sha256(path.read_bytes()).hexdigest()==s['sha256']
    t,im,precise = decode(path)
    assert len(t)==s['fps']*40 and np.max(abs(t-np.arange(len(t))/s['fps']))<.001
    ref = initial_frame(path)
    observed = list(stream(t,im,precise,ref))
    history = [r for r,x in observed]
    grids = [x for r,x in observed if x is not None]
    by_end = {a['meta']['tick']*s['fps']:a['ref'] for a in history if a['meta']['tick'] in TICKS}
    assert len(by_end)==len(TICKS)
    cuts = {}
    for label,i in schedule(s).items():
        if i>=len(t):
            cuts[label]=None
            continue
        result = by_end.get(i)
        if result is None:
            result = comparison(*observe(t[:i+1],im[:i+1],precise[:i+1]),ref)
        cuts[label]=dict(stop=float(t[i]),**result)
    store(file,history,grids,ref,cuts)


def worker(job):
    torch.set_num_threads(1)
    name,seed = job
    for s in render(name,seed):
        extract(name,s)


if __name__=='__main__':
    jobs = []
    for name in sys.argv[1:]:
        for folder in ('clips','vistas'):
            (ROOT/name/folder).mkdir(exist_ok=True,parents=True)
        jobs.extend((name,i) for i in SETS[name])
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','9'))) as pool:
        for i,_ in enumerate(pool.map(worker,jobs),1):
            if i%8==0 or i==len(jobs):
                print(i,len(jobs),round(time.monotonic()-start,1),flush=True)
