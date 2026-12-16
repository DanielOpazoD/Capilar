"""Lectura de la réplica y el desarrollo. Una evaluación independiente por prefijo."""
from concurrent.futures import ProcessPoolExecutor
import os
import sys
import time
import numpy as np
import torch
from replica39 import frames as test_frames
from banco39 import frames as dev_frames
from extraer39 import series
from observar39 import save
from prefijos39 import ROOT,prefixes,TICKS
from observar38 import decode,observe
from inferir37 import initial_frame,stability
from comparador38 import before
from comparador39 import schedule,comparison
from inferir36 import score
from inferir38 import clocks,change_speed
from politica38 import decision,policy


def reading(m,x,rest):
    out = dict(meta=m,ref={})
    if x is None:
        return out
    b,q = before(x,m,lambda:rest)
    out.update(b=b,q=q)
    if 'final' not in b:
        return out
    v = clocks(x[None])[0]
    r = decision(b,v,policy())
    if 'final' not in r:
        return out
    out['ref'] = {'38':r['final'],'38c':r['final'] if r['confirmed'] else None,'start38':m['onset']}
    if r['confirmed']:
        f = score(change_speed(x[None],.56)[:,:106])
        v['f56'] = float((f['time'][0]+f['history'][0])*.5/.56)
        out.update(v=v,rest=stability(x[:106],m,rest))
    return out


def worker(job):
    bank,spec = job
    torch.set_num_threads(1)
    key = spec['key']
    dest = ROOT/bank/'scores'/(key+'.json')
    if dest.exists():
        return
    if bank in ('ajuste','riesgo'):
        hist = [reading(*r) for r in series(ROOT/bank/'series'/(key+'.npz'))]
        save(dest,dict(history=hist))
        return
    path = ROOT/bank/'clips'/(key+'.mp4')
    t,small,precise = decode(path)
    assert len(t)==40*spec['fps'] and np.max(abs(t-np.arange(len(t))/spec['fps']))<.001
    rest = initial_frame(path)
    hist = [reading(dict(meta,tick=tick),x,rest) for tick,meta,x in prefixes(t,small,precise)]
    assert len(hist)==len(TICKS)
    by_end = {a['meta']['tick']*spec['fps']:a['ref'] for a in hist}
    cuts = {}
    for label,j in schedule(spec).items():
        if j>=len(t):
            cuts[label] = None
            continue
        result = by_end.get(j)
        if result is None:
            result = comparison(*observe(t[:j+1],small[:j+1],precise[:j+1]),rest)
        cuts[label] = dict(stop=float(t[j]),**result)
    save(dest,dict(history=hist,cuts=cuts))


if __name__=='__main__':
    with ProcessPoolExecutor(int(os.getenv('NCPU','6'))) as pool:
        for bank in sys.argv[1:]:
            (ROOT/bank/'scores').mkdir(exist_ok=True)
            start = time.monotonic()
            frames = dev_frames if bank in ('ajuste','riesgo') else test_frames
            jobs = [(bank,s) for s in frames(bank)]
            for i,_ in enumerate(pool.map(worker,jobs),1):
                if i%20==0 or i==len(jobs):
                    print(bank,i,len(jobs),round(time.monotonic()-start,2),flush=True)
