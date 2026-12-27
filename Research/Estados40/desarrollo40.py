"""Recuperar únicamente los bancos de ajuste, con registro causal en cada visita."""
from concurrent.futures import ProcessPoolExecutor
import json
import os
import time
import torch
import numpy as np
from banco39 import ROOT as PREV,frames as previous
from banco40 import ROOT
from extraer39 import folder,series
from extraer40 import store
from observar38 import decode,observe

DEV = ('ajuste','riesgo')


def recover(job):
    torch.set_num_threads(1)
    bank,key = job
    if bank not in DEV:
        raise ValueError(bank)
    dst = ROOT/bank/'vistas'/(key+'.npz')
    if dst.exists():
        return
    base = PREV/bank
    history = json.loads((base/'escalas'/(key+'.json')).read_text())
    if not history:
        history = json.loads((base/'scores'/(key+'.json')).read_text())['history']
    cache = {m['tick']:(m,x,rest) for m,x,rest in series(base/'series'/(key+'.npz'))}
    rest = next(iter(cache.values()))[2]
    images = None
    grids = []
    for obs in history:
        meta = obs['meta']
        tick = meta['tick']
        if meta['reason']:
            continue
        if tick in cache:
            m,x,_ = cache[tick]
        else:
            if images is None:
                images = decode(folder(bank)/(key+'.mp4'))
            t,im,precise = images
            n = np.searchsorted(t,tick+1.e-7,side='right')
            a,x = observe(t[:n],im[:n],precise[:n])
            m = dict(a,tick=tick)
        assert m==meta and x is not None
        grids.append(x)
    store(dst,history,grids,rest,{})


if __name__=='__main__':
    with ProcessPoolExecutor(int(os.getenv('NCPU','3'))) as pool:
        for bank in DEV:
            (ROOT/bank/'vistas').mkdir(exist_ok=True,parents=True)
            jobs = [(bank,r['key']) for r in previous(bank)]
            start = time.monotonic()
            for i,_ in enumerate(pool.map(recover,jobs),1):
                if i%25==0 or i==len(jobs):
                    print(bank,i,len(jobs),round(time.monotonic()-start,1),flush=True)
