"""Verdad fotométrica independiente. Solo para evaluar y calibrar, nunca para inferir."""
from concurrent.futures import ProcessPoolExecutor
import json
import os
import sys
import time
import numpy as np
import torch
from banco41 import ROOT,frames
from banco40 import ROOT as OLD,frames as development
from replica40 import scenes
from gemelos41 import decode_checked,coordinates,grid,identical
from cromatico41 import latest,color
from observar39 import save
from perfil40 import fit
from prefijos39 import TICKS
from observar38 import AXIS

DEV = ('examen','dificil','pares')
CAL = ('replica','estres','gemelos')
TEST = ('nuevo','limite','pausa')


def source(bank):
    if bank in DEV:
        return OLD/bank,development(bank)
    if bank in CAL:
        return OLD/bank,scenes(bank)
    if bank in TEST:
        return ROOT/bank,frames(bank)
    raise ValueError(bank)


def marks(s):
    if s['T']:
        end = s['start']+s['T']
        times = [(str(dt),end+dt) for dt in (-.5,1.,3.,4.5)]
    else:
        times = [(str(t),s['start']+t) for t in (15.,25.)]
    return {label:max((t for t in TICKS if t<=stop+1.e-7),default=None)
            for label,stop in times if stop<40.}


def record(job):
    torch.set_num_threads(1)
    bank,base,s,c = job
    dest = ROOT/'verdad'/bank/(s['key']+'.json')
    if dest.is_file():
        return
    assert identical(s,c)
    with np.load(base/'vistas'/(s['key']+'.npz'),allow_pickle=False) as f:
        hist = json.loads(str(f['history']))
        it = iter(f['x'])
        grids = {r['meta']['tick']:next(it) for r in hist if not r['meta']['reason']}
    out = {}
    both = None
    for tick in set(marks(s).values()):
        if tick not in grids:
            continue
        if both is None:
            t,im,raw = decode_checked(base,s)
            tc,_,other = decode_checked(base,c)
            assert np.array_equal(tc,t)
            both = True
        n = np.searchsorted(t,tick+1.e-7,side='right')
        track = coordinates(t,im,n)
        x = grid(t,raw,n,track)
        np.testing.assert_allclose(x,grids[tick],rtol=0.,atol=1.e-6)
        y = grid(t,other,n,track)
        v = x[:,-1]>.5
        assert np.array_equal(v,y[:,-1]>.5)
        signal = color(x[v])
        curve = fit(AXIS[v].astype(float),v,signal)
        if 'limit' not in curve:
            continue
        out[str(tick)] = dict(truth=latest(y),recent=latest(x),tail=float(np.median(signal[-2:])),
                              free=curve['limit'],elapsed=tick-s['start'])
    save(dest,out)


if __name__=='__main__':
    import itertools
    jobs = []
    for name in sys.argv[1:]:
        base,items = source(name)
        (ROOT/'verdad'/name).mkdir(exist_ok=True,parents=True)
        for _,group in itertools.groupby(items,key=lambda r:r['seed']):
            rows = list(group)
            c = next((r for r in rows if r['kind']=='control'),None)
            if c:
                jobs.extend((name,base,s,c) for s in rows if s['kind']!='control' and not s['slot'])
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','3'))) as pool:
        for i,_ in enumerate(pool.map(record,jobs),1):
            if i%40==0 or i==len(jobs):
                print(i,len(jobs),round(time.monotonic()-start,1),flush=True)
