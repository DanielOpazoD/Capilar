"""Las etiquetas del simulador se asocian después de describir cada prefijo."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import os,json,time
import numpy as np
from banco45 import load_track
from banco48 import ROOT,LEARN,DEV,records
from observar48 import describe

def row(job):
    folder,key = job
    z = load_track(folder/(key+'.npz'))
    if not z:
        return
    return describe(z)

def cache(inputs,name):
    with ProcessPoolExecutor(int(os.getenv('NCPU','5'))) as pool:
        v = list(pool.map(row,[(f,r['key']) for f,r in inputs],chunksize=12))
    ok = [(r,x) for (_,r),x in zip(inputs,v,strict=True) if x]
    print(name,len(inputs),len(ok),[(k,np.shape(value)) for k,value in ok[0][1].items()],flush=True)
    z = {k:np.stack([x[k] for _,x in ok]) for k in ok[0][1]}
    np.savez(ROOT/(name+'.npz'),**z,keys=[r['key'] for r,x in ok])

if __name__=='__main__':
    cache(list(records(LEARN+DEV)),'previos')
    from frentes48 import BANK
    cache(list(records((BANK['curso'],))),'curso')
    from apoyo48 import TRAIN
    cache(list(records((TRAIN,))),'apoyo')
