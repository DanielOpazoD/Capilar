"""Familias nuevas, todas distintas de la prueba inicial de referencia final."""
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json
import sys
import numpy as np
import banco30
from seguimiento31 import render24

SPLITS={'entrenaL':(31803,144,8),'calibraL':(31813,60,8),'examenL':(31823,168,10)}


def design(name):
    seed,n,m=SPLITS[name]
    banco30.SETS[name]=(seed,n,10)
    rng=np.random.default_rng(seed+23)
    times=np.stack([rng.uniform(a,b,n) for a,b in [(.8,3.),(3.,6.),(6.,8.),(8.,10.)]],axis=1)
    cameras=rng.permutation(n)%4==0
    for row in banco30.design(name):
        if m==8 and row['control']:
            continue
        if not row['control']:
            row['cfg']['t90']=float(times[row['group'],row['slot']])
        row['cameraShift']=bool(cameras[row['group']])
        yield row


def make(d,name):
    dest=d/name/'clips'
    dest.mkdir(parents=True,exist_ok=False)
    jobs=defaultdict(list)
    for r in design(name):
        jobs[r['group']].append(r)
    _,n,m=SPLITS[name]
    if len(jobs)!=n or any(len(g)!=m for g in jobs.values()):
        raise ValueError('Familias incompletas')
    with ProcessPoolExecutor(9) as pool,(dest.parent/'truth.jsonl').open('x') as f:
        for rows in pool.map(render24,((dest,g) for g in jobs.values())):
            for row in rows:
                print(json.dumps(row,allow_nan=False),file=f,flush=True)


if __name__=='__main__':
    d=Path(sys.argv[1])
    name=sys.argv[3]
    if sys.argv[2]=='crear':
        make(d,name)
    elif sys.argv[2]=='leer':
        from ventana31 import collect
        _,n,m=SPLITS[name]
        collect(d,name,n*m,name+'.npz')
    else:
        raise ValueError('Tarea desconocida')
