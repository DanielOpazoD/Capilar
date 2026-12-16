"""Control adicional de causalidad para cada cifra, incluida la propuesta de Fable."""
from concurrent.futures import ProcessPoolExecutor
import json
import os
import numpy as np
import torch
from banco42 import ROOT,decode,observations,initial_frame,save
from salvaguarda41 import config
from politica42 import READERS


def check(r):
    torch.set_num_threads(1)
    path = ROOT/'clips'/(r['key']+'.mp4')
    t,im,raw = decode(path)
    rest = initial_frame(path)
    cfg = config('41C')
    rng = np.random.default_rng(int(r['key'][:12],16))
    groups = {}
    for arm in ('41C','42A','42F','42'):
        tick = r[arm]['at']
        if tick:
            groups.setdefault(tick,[]).append(arm)
    # La misma visita permite comprobar todas las reglas con un solo registro.
    results = {}
    for tick,arms in groups.items():
        u,v = im.copy(),raw.copy()
        suffix = t>tick+1.e-7
        u[suffix] = rng.integers(0,256,size=u[suffix].shape,dtype=np.uint8)
        v[suffix] = u[suffix].astype(v.dtype)
        seq = []
        for x in observations(t,u,v,rest):
            seq.append(x)
            if x['m']['tick']>=tick:
                break
        for arm in arms:
            e = list(READERS[arm](seq,cfg))[-1]['event']
            results[arm] = bool(e and e['at']==tick and abs(e['t90']-r[arm]['time'])<.0001)
    return dict(key=r['key'],checks=results)


if __name__=='__main__':
    jobs = [r for r in json.loads((ROOT/'lecturas.json').read_text()) if r['41C']['issued']]
    with ProcessPoolExecutor(int(os.getenv('NCPU','8'))) as pool:
        out = list(pool.map(check,jobs))
    assert all(all(v['checks'].values()) for v in out)
    save(ROOT/'ruido.json',out)
    print({k:sum(k in r['checks'] for r in out) for k in ('41C','42F','42A','42')})
