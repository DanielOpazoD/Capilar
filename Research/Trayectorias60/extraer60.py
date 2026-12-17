"""Crear la caché de pares por video. Las etiquetas no entran en register."""
import os,time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from banco60 import ROOT,pool_init
from historia60 import location
from banco45 import load_track
from candidato59 import prev
from zonas60 import register

def job(item):
    slot,seed,bank,key,at,onset = item
    path,p = location(dict(seed=int(seed),bank=bank,key=key))
    t,im,raw = prev.decode(path)
    z = load_track(p)
    assert abs(z['m']['onset']-onset)<1.e-6
    x = register(t,raw,z,at)
    return x

def main():
    pool_init()
    with np.load(ROOT/'anterior.npz') as data:
        tasks = [(i,r[0],k,q,*r[-2:]) for i,(k,q,r) in enumerate(zip(data['bank'],data['key'],data['y']))]
    n = 180
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','5')),initializer=pool_init) as pool:
        for i in reversed(range(0,len(tasks),n)):
            dest = ROOT/f'zonas-{i}.npz'
            if dest.exists():
                continue
            subset = tasks[i:i+n]
            obs = list(pool.map(job,subset,chunksize=3))
            np.savez(dest,key=[r[3] for r in subset],**{k:np.stack([r[k] for r in obs]) for k in obs[0]})
            print(i,len(obs),round(time.monotonic()-start,1),flush=True)

if __name__=='__main__':
    main()
