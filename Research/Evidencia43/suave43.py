"""Contraprueba independiente de Neon. Meseta con primera y segunda derivadas continuas."""
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch
import json
import os
import time
import numpy as np
import torch
from banco43 import ROOT,Movie,specs,SETS,read_grid,initial_frame,stream,encode,save,sha256,AXIS
from mapas43 import map_grid

IDS = range(1432001,1432049)


class Still(Movie):
    def profile(self,t,r):
        u = np.clip(np.asarray(t)/r['stop'],0.,1.)
        return r['level']+(1.-r['level'])*(1.-u)**3


def job(seed):
    torch.set_num_threads(1)
    folder = ROOT/'suave'
    index = folder/'manos'/f'{seed}.json'
    if not index.is_file():
        with patch.dict(SETS,examen=IDS):
            r = next(specs('examen',seed))
        j = int(np.random.default_rng(4358).permutation(len(IDS))[seed-IDS.start])
        r.update(key=sha256(f'43/suave/{seed}'.encode()).hexdigest()[:24],
                 T=None,rest=None,group='suave',stop=float(np.random.default_rng(seed).uniform(7.,13.)),
                 noise=430000000+seed,level=(.20,.15,.13,.11)[j%4],alt=False)
        save(index,Still(r).render(r,folder/'clips'))
    r = json.loads(index.read_text())
    out = folder/'mallas'/(r['key']+'.npz')
    if out.exists():
        return
    p,t,im,raw = read_grid(folder,r)
    rest = initial_frame(p)
    pairs = list(stream(t,im,raw,rest))
    grids = [x for row,x in pairs if x is not None]
    grids = np.stack(grids) if grids else np.empty((0,len(AXIS),265),'f')
    seq = encode([row for row,_ in pairs],grids,rest)
    levels = map_grid(seq,grids)
    with out.with_suffix('.part').open('wb') as f:
        np.savez(f,x=grids,seq=json.dumps(seq,allow_nan=False),levels=levels)
    out.with_suffix('.part').replace(out)


def cases():
    for seed in IDS:
        r = json.loads((ROOT/'suave'/'manos'/f'{seed}.json').read_text())
        with np.load(ROOT/'suave'/'mallas'/(r['key']+'.npz'),allow_pickle=False) as z:
            seq = json.loads(str(z['seq']))
            grids = iter(z['levels'])
            for x in seq:
                if not x['m']['reason']:
                    x['levels'] = next(grids)
            assert next(grids,None) is None
        yield r,seq


if __name__=='__main__':
    for tag in ('manos','clips','mallas'):
        (ROOT/'suave'/tag).mkdir(exist_ok=True,parents=True)
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','5'))) as pool:
        for i,_ in enumerate(pool.map(job,IDS),1):
            if i%8==0:
                print(i,round(time.monotonic()-start,1),flush=True)
