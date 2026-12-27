"""Comprobación externa de la segunda regla, con manos nuevas y misma distribución de frontera."""
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import json,os
from unittest.mock import patch
import frontera62 as f
from banco62 import ROOT,pool_init
NAME='contraprueba'
DIR=ROOT/NAME
HANDS=range(1824001,1824201)
def worker(i):
    with patch.object(f,'DIR',DIR):return f.run(i)

if __name__=='__main__':
    DIR.mkdir(exist_ok=True,parents=True)
    batches=[];rows=[]
    with ProcessPoolExecutor(int(os.getenv('NCPU','4')),initializer=pool_init) as p:
        for seed in p.map(worker,HANDS):
            a=DIR/f'{seed}.npz'
            if a.exists():
                with np.load(a,allow_pickle=False) as data:z=dict(data)
                z['index']+=len(rows)
                batches.append(z)
            rows.extend(json.loads(a.with_suffix('.json').read_text()))
            if seed%20==0:print(seed,len(rows),flush=True)
    assert len({r['sha'] for r in rows})==600
    np.savez_compressed(ROOT/(NAME+'.npz'),**{k:np.concatenate([v[k] for v in batches]) for k in batches[0]})
    (ROOT/(NAME+'.json')).write_text(json.dumps(rows))
