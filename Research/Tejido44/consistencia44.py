"""Comprobación direccional de color. Esta información solo puede vetar."""
from concurrent.futures import ProcessPoolExecutor
import os
import sys
import time
import numpy as np
from representacion40 import CORE,OUTER
from estable44 import load
from banco44 import samples,save,ROOT


def chroma(x):
    y = np.log(x.clip(.022,.99))
    return y[...,1]-y[...,0]


def gates(z,end):
    if z is None or 'rest' not in z or float(z['rest_support'])<.32:
        return {}
    m = z['m']
    good = (z['support']>=.40)&(z['spread']<1.25)
    signal = chroma(z['rgb'])-chroma(z['rest'])
    at = z['at']
    out = {}
    for tick in range(m['at'],min(39,int(end+1.e-7))+1):
        ix = good&(at<=tick+1.e-7)&(at>tick-1.5)
        if ix.sum()<9 or tick-at[ix][-1]>.3:
            continue
        delta = np.median(signal[ix],axis=0)
        center = np.median(delta[list(CORE)])
        field = np.median(delta[:25])
        edge = np.median(delta[list(OUTER)])
        out[str(tick)] = dict(core=float(center),field=float(field),edge=float(edge),
                        alternate=float(np.median(delta[25:50])),worst=float(np.quantile(delta[:25],.75)),
                        near=float(np.median(delta[50:68])),far=float(np.median(delta[68:86])),
                        scatter=float(np.median(abs(delta[:25]-field))),overlap=float(np.mean(z['support'][ix])))
    return out


def job(item):
    name,r = item
    path = ROOT/name/'reposo'/(r['key']+'.json')
    if path.exists():
        return
    save(path,gates(load(name,r),r['start']+r['length']-1./r['fps']))


if __name__=='__main__':
    with ProcessPoolExecutor(4) as pool:
        for name in sys.argv[1:]:
            dest = ROOT/name/'reposo'
            dest.mkdir(parents=True,exist_ok=True)
            rows = list(samples(name))
            start = time.monotonic()
            while len(list((ROOT/name/'estable').glob('*.npz')))<len(rows):
                if time.monotonic()-start>900:
                    raise TimeoutError(name)
                time.sleep(2)
            list(pool.map(job,((name,r) for r in rows)))
            print(name,len(rows),flush=True)
