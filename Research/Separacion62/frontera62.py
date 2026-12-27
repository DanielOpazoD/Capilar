"""Solo controles de desarrollo. No tocar las semillas de las tres pruebas ni de la intervención."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json,os
from pathlib import Path
import numpy as np
from banco62 import ROOT,setup,render,observe,pool_init

HANDS=range(1818001,1818241)
DIR=ROOT/'frontera'
def run(seed):
    c,h=setup(('estres','ajuste','replica')[seed%3],seed)
    u=np.random.default_rng([623481,seed])
    clips=[];rows=[]
    rules=[('detenido',u.uniform(4.5,9.5),.101),
           ('parcial',u.uniform(1.5,6.5),u.uniform(.1001,.116)),
           ('activo',u.uniform(10.01,11.7),.105)]
    for j,(kind,v,bound) in enumerate(rules):
        key=sha256(f'62/{seed}/{j}'.encode()).hexdigest()[:24]
        cfg=dict(c,key=key,law61=kind,goal=None,virtual=float(v),limit61=float(bound))
        rec,_,_=render(DIR,h,cfg)
        obs,reason=observe(DIR/(key+'.mp4'))
        rows.append(dict(seed=seed,kind=kind,T=None,reason=reason,key=key,sha=rec['sha256']))
        if obs:clips.append(dict(index=j,**{k:obs[k] for k in ['x','q','support','rest']}))
    if clips:np.savez(DIR/f'{seed}.npz',**{k:np.stack([v[k] for v in clips]) for k in clips[0]})
    (DIR/f'{seed}.json').write_text(json.dumps(rows))
    return seed

if __name__=='__main__':
    DIR.mkdir(exist_ok=True,parents=True)
    batches=[];rows=[]
    with ProcessPoolExecutor(int(os.getenv('NCPU','7')),initializer=pool_init) as p:
        for seed in p.map(run,HANDS):
            f=DIR/f'{seed}.npz'
            if f.exists():
                with np.load(f,allow_pickle=False) as data:z=dict(data)
                z['index']+=len(rows);batches.append(z)
            rows.extend(json.loads(f.with_suffix('.json').read_text()))
            if seed%10==0:print(seed,len(rows),flush=True)
    assert len({r['sha'] for r in rows})==720
    np.savez_compressed(ROOT/'frontera.npz',**{k:np.concatenate([v[k] for v in batches]) for k in batches[0]})
    (ROOT/'frontera.json').write_text(json.dumps(rows))
