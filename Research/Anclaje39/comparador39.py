"""Medición ciega en MP4 independientes. Solo el planificador accede a los tiempos simulados."""
from concurrent.futures import ProcessPoolExecutor
import os
import sys
import time
import json
import numpy as np
import torch
from prefijos39 import ROOT,TICKS,prefixes
from observar38 import decode,observe
from inferir37 import initial_frame
from comparador38 import before
from inferir38 import clocks
from politica38 import decision,policy
from banco39 import MARGINS,seeds
from observar39 import snapshots,save


def comparison(meta,x,rest):
    if x is None:
        return {}
    b,_ = before(x,meta,lambda:rest)
    if 'final' not in b:
        return {}
    v = clocks(x[None])[0]
    result = decision(b,v,policy())
    return {'38':result['final'],'38c':result['final'] if result['confirmed'] else None,
            'start38':meta['onset']}


def schedule(spec):
    if spec['kind']=='positivo':
        elapsed = {'antes':spec['T']-.50,'f20':20.,'f27':27.,'f35':35.}
        for name,origin in [('t90',spec['T']),('t99',spec['rest'])]:
            for dt in MARGINS:
                elapsed[f'{name}_{dt:g}'] = origin+dt
        return {k:round(spec['fps']*spec['start'])+int(np.floor(v*spec['fps']+1.e-7)) for k,v in elapsed.items()}
    return {f'a{tick}':tick*spec['fps'] for tick in TICKS}


def scan(bank,spec):
    key = spec['key']
    dest = ROOT/bank/'comparador'/(key+'.json')
    if dest.exists():
        return
    path = ROOT/bank/'clips'/(key+'.mp4')
    t,small,precise = decode(path)
    assert len(t)==40*spec['fps'] and np.max(abs(t-np.arange(len(t))/spec['fps']))<.001
    rest = initial_frame(path)
    timed = list(prefixes(t,small,precise))
    history = snapshots([(dict(meta,tick=tick),grid,rest) for tick,meta,grid in timed])
    by_end = {tick*spec['fps']:(m,x) for tick,m,x in timed}
    assert len(history)==len(TICKS)
    results = {}
    for label,j in schedule(spec).items():
        if j>=len(t):
            results[label] = None
            continue
        if j in by_end:
            m,x = by_end[j]
        else:
            m,x = observe(t[:j+1],small[:j+1],precise[:j+1])
        results[label] = dict(stop=float(t[j]),**comparison(m,x,rest))
    save(dest,dict(history=history,cuts=results))


def worker(job):
    bank,i = job
    torch.set_num_threads(1)
    file = ROOT/bank/f'{i}.json'
    start = time.monotonic()
    while not file.is_file():
        if time.monotonic()-start>1200:
            raise TimeoutError(file)
        time.sleep(1.)
    for row in json.loads(file.read_text()):
        scan(bank,row)


def run(names):
    with ProcessPoolExecutor(int(os.getenv('NCPU','8'))) as pool:
        for bank in names:
            if bank not in ('prueba','borde'):
                raise ValueError(bank)
            (ROOT/bank/'comparador').mkdir(parents=True,exist_ok=True)
            start = time.monotonic()
            for j,_ in enumerate(pool.map(worker,[(bank,i) for i in seeds(bank)]),1):
                if j%8==0:
                    print(bank,j,round(time.monotonic()-start,2),flush=True)


if __name__=='__main__':
    run(sys.argv[1:])
