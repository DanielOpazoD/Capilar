"""Entrenar solo en las primeras cuatro series históricas. Quinta como desarrollo."""
from concurrent.futures import ProcessPoolExecutor
import os,json
from pathlib import Path
import numpy as np
from banco46 import ROOT,curve,save
from preparar46 import BANKS,examples,source
from optica46 import encode

def job(job):
    r,b = job
    row,s,ref = source(r['key'])
    if s is None:
        return []
    views = row['views']
    out = []
    for v in views:
        p = encode(s,ref,v,views)
        if p is None or p[1] is None:
            continue
        t = v['at']-r['start']
        delta = t-(r['T'] or (r['stop']+r['ramp']))
        valid = r['group']!='control'
        # Las detenciones sirven para localizar el fin del cambio, sin darles permiso de cruce.
        label = [valid,delta,valid and r['T']!=None and delta>=0.,
                 .4 if not valid else float(curve(t,r)),r['group']=='retoma']
        out.append((p[0],p[1],label,r['key'],v['at']))
    return out

if __name__=='__main__':
    with ProcessPoolExecutor(int(os.getenv('NCPU','9'))) as pool:
        for name in BANKS:
            rows = [x for part in pool.map(job,examples([name]),chunksize=5) for x in part]
            clock,ref,y,keys,tick = map(np.asarray,zip(*rows,strict=True))
            assert np.isfinite(clock).all() and np.isfinite(ref).all()
            np.savez(ROOT/(name+'.npz'),x=clock.astype('f'),v=ref.astype('f'),y=y,k=keys,t=tick)
            print(name,clock.shape,ref.shape,flush=True)
