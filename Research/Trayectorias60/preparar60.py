"""Emparejar zonas observadas y controles de desplazamiento común por clave."""
import numpy as np
import sys,time
from banco60 import ROOT,pool_init
from contraste60 import curves,features

def build(start=0):
    pool_init()
    with np.load(ROOT/'anterior.npz') as z:
        keys,origin,c = (z[k] for k in ('key','origin','times'))
    for i in reversed(range(start,len(keys),180)):
        dest = ROOT/f'alineadas-{i}.npz'
        if dest.exists():
            continue
        f = ROOT/f'material-{i}.npz'
        while not f.exists() or time.time()-f.stat().st_mtime<.5:
            time.sleep(1.)
        with np.load(f) as z:
            n = len(z['key'])
            assert np.array_equal(keys[i:i+n],z['key'])
            a = {k:z[k] for k in ('t','rgb','local','shift','q')}
        both = {}
        for name,active in [('a',True),('b',False)]:
            seq,info = curves(**a,origin=origin[i:i+n],active=active)
            both[name] = seq
            both[name+'f'] = features(seq,c[i:i+n])
            if active:
                both['info'] = info
        np.savez(dest,key=keys[i:i+n],**both)
        print(i,n,flush=True)

def read(start=0):
    with np.load(ROOT/'anterior.npz') as z:
        data = {k:z[k][start:] for k in z.files}
    seq = []
    for i in range(start,len(data['y'])+start,180):
        with np.load(ROOT/f'alineadas-{i}.npz') as z:
            seq.append(dict(z))
    out = {k:np.concatenate([x[k] for x in seq]) for k in seq[0]}
    assert np.array_equal(out['key'],data['key'])
    return dict(data,**out)

if __name__=='__main__':
    build()
