"""Conservar por separado las coordenadas observadas y los desenlaces."""
import os,sys,time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from trazas49 import extract
from base49 import ROOT,FIT,VALID,PILOT,records,TEST

BANKS = {'ajuste':FIT,'desarrollo':VALID,'piloto':(PILOT,),**TEST}

def create(name):
    start = time.monotonic()
    slots = list(records(BANKS[name]))
    with ProcessPoolExecutor(int(os.getenv('NCPU','5'))) as pool:
        values = pool.map(extract,[(f,r['key']) for f,r in slots],chunksize=20)
        items = [(r['key'],x) for (_,r),x in zip(slots,values,strict=True) if x]
    keys = [k for k,_ in items]
    assert len(keys)==len(set(keys))
    fields = {k:np.stack([v[k] for _,v in items]) for k in items[0][1]}
    np.savez(ROOT/(name+'.npz'),keys=keys,**fields)
    print(name,len(slots),len(keys),round(time.monotonic()-start,1),flush=True)

def data(name):
    rows = {v['key']:v for f,v in records(BANKS[name])}
    with np.load(ROOT/(name+'.npz'),allow_pickle=False) as f:
        keys = f['keys']
        return {k:f[k] for k in f if k!='keys'},[rows[k] for k in keys]

if __name__=='__main__':
    for name in sys.argv[1:] or ['ajuste','desarrollo','piloto']:
        create(name)
