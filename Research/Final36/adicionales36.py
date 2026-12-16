"""Falsación del atajo de duración y de la detección de fin sin meseta."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json
import os
import sys
import tempfile
import numpy as np
import torch
from observar36 import ROOT,observe,decode
from escenarios36 import load,seeds,Moving,prior

DELAYS=(2.,4.5,5.,10.)
STRESS=range(880001,880065)


class Drift(Moving):
    def profile(self,t,r):
        # Hasta 10 s permanece al menos un 28 % de déficit. No hay cruce.
        if r['kind']=='rampa':
            return np.clip(1.-np.maximum(t,0.)*r['rate'],.2,1.)
        return super().profile(t,r)


def run_one(job):
    seed,kind=job
    dst=ROOT/kind/f'{seed}.npz'
    if dst.exists():
        return
    torch.set_num_threads(1)
    items=[]
    mats=[]
    with tempfile.TemporaryDirectory() as tmp:
        if kind=='demora':
            rows=load('examen',seed)
            folder=ROOT/'examen/clips'
        else:
            folder=Path(tmp)
            rng=np.random.default_rng([36087,seed])
            r=next(prior(seed,'examen'))
            r.update(T=float(rng.uniform(12.,18.)),rate=float(rng.uniform(.03,.072)),length=10.+1./r['fps'])
            scene=Drift(r)
            rows=[scene.render(dict(r,key=r['key']+name,kind=name,T=t),folder) for name,t in
                  [('rampa',None),('muyLento',r['T'])]]
        for r in rows:
            path=folder/(r['key']+'.mp4')
            t,im,precise=decode(path)
            if kind=='demora':
                anchor=next(v['T'] for v in rows if v['T'] and v['slot']==r['slot'])
                windows=[(f't90_{s:g}',anchor+s) for s in DELAYS]
            else:
                windows=[(f'fijo_{s}',s) for s in (5,8,10)]
            for label,at in windows:
                n=int(np.floor((at+r['start'])*r['fps']+1.e-7))+1
                assert n<=len(t)
                meta,x=observe(t[:n],im[:n],precise[:n])
                items.append(dict(group=seed,key=r['key'],T=r['T'] or 0.,label=label,
                                  start=r['start'],duration=float(t[n-1]-r['start']),kind=r['kind'],**meta))
                if x is not None:
                    mats.append(x)
    with dst.with_suffix('.part').open('wb') as f:
        np.savez(f,records=json.dumps(items,allow_nan=False),
                 matrices=np.stack(mats) if mats else np.empty((0,106,265),'f'))
    dst.with_suffix('.part').replace(dst)


def ids(kind):
    if kind not in ('demora','estres'):
        raise ValueError(kind)
    return seeds('examen') if kind=='demora' else STRESS


def stream(kind):
    for seed in ids(kind):
        with np.load(ROOT/kind/f'{seed}.npz') as f:
            entries=json.loads(str(f['records']))
            matrices=iter(f['matrices'])
        for item in entries:
            yield item,next(matrices) if not item['reason'] else None
        assert next(matrices,None) is None


if __name__=='__main__':
    for kind in sys.argv[1:]:
        (ROOT/kind).mkdir(exist_ok=True)
        with ProcessPoolExecutor(int(os.getenv('NCPU','6'))) as pool:
            for i,_ in enumerate(pool.map(run_one,[(s,kind) for s in ids(kind)]),1):
                if i%8==0:
                    print(kind,i,flush=True)
