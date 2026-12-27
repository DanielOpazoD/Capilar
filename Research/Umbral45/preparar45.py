"""Entrenamiento sobre familias anteriores. El código del examen no importa este módulo."""
from concurrent.futures import ProcessPoolExecutor
import json
import time
import os
import sys
import torch
import numpy as np
from fuentes45 import ROOT,TRAIN,clips,target,track,save
from banco43 import curve
from optica45 import photo,END


def sample(item):
    torch.set_num_threads(1)
    name,r = item
    start = time.monotonic()
    while not target(name,r).exists():
        if time.monotonic()-start>1800:
            raise TimeoutError(name)
        time.sleep(1.)
    p = photo(track(name,r))
    if not p or abs(p['m']['onset']-r['start'])>.18 or p['mask'].sum()<22:
        return None
    shift = p['m']['onset']-r['start']
    when = shift+p['actual']
    told = curve(when,r)
    visible = curve(END+shift,r)
    # Objetivo de velocidad local independiente de si en el futuro se reanudará.
    drop = curve(END+shift-2.0,r)-visible
    return dict(x=p['x'],m=p['mask'],at=when,d=told,end=visible,drop=drop,
          t=r['T'] or 0.,seed=r['seed'],off=shift,control=int(r['group']=='control'),
          family=('normal','retoma','parcial','supera','control').index(r['group']))


def run(names):
    with ProcessPoolExecutor(int(os.getenv('NCPU','3'))) as pool:
        for name in names:
            dest = ROOT/(name+'.npz')
            if dest.exists():
                continue
            batch = list(clips(name))
            data = [v for v in pool.map(sample,batch) if v is not None]
            rows = {k:np.asarray([v[k] for v in data]) for k in data[0]}
            print(name,len(batch),rows['x'].shape,len(set(rows['seed'])),flush=True)
            with dest.with_suffix('.part').open('wb') as f:
                np.savez(f,**rows)
            dest.with_suffix('.part').replace(dest)


if __name__=='__main__':
    run(sys.argv[1:] or TRAIN)
