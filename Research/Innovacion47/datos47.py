"""Formar un curso con 44 y 45. La ronda 46 sirve exclusivamente de desarrollo."""
from concurrent.futures import ProcessPoolExecutor
import os,json
import numpy as np
from banco44 import samples,ROOT as OLD44,curve as law44
from banco45 import load_track,ROOT as OLD45,curve as law45
from banco46 import ROOT as OLD46
from preparar46 import examples
from banco47 import ROOT,save
from senal47 import packet,TICKS

def prior():
    for bank in ('escuela','desarrollo','calibracion','breves','mixto'):
        for r in samples(bank):
            yield OLD44/bank,r,44
    for r,b in examples():
        yield OLD45/b,r,45

def development():
    for b in ('general','limite'):
        for r in json.loads((OLD46/b/'lecturas.json').read_text()):
            yield OLD46/b,r,46

def sample(job):
    folder,r,version = job
    z = load_track(folder/'estable'/(r['key']+'.npz'))
    s = packet(z,r['start']+r['length']-1./r['fps'])
    if not s:
        return
    u = TICKS-r['start']
    t = r['T']
    valid = t is not None
    law = law44 if version==44 else law45
    d = law(u,r)
    active = (law(u-.65,r)-d)>.002
    if r['group']=='control':
        d = np.ones_like(u)
    elapsed = TICKS-s['m']['onset']
    # La confirmación se juzga en el reloj del archivo. El T90 se fecha desde la retirada.
    labels = np.column_stack([d,active,(u>=(t or 1.e4)),np.full_like(u,valid),
                 np.full_like(u,r['group']=='control'),elapsed-(t or 0.),elapsed,
                 (r['group']=='retoma')&(u>r.get('resume',r['stop']+r['delay'])),
                 np.full_like(u,s['has'])])
    return (s['x'],s['y'],s['guard'],s['live'],s['issued'],labels.astype('f'),r['seed'],r['key'])

def collect(jobs,part):
    with ProcessPoolExecutor(int(os.getenv('NCPU','6'))) as pool:
        rows = [s for s in pool.map(sample,jobs,chunksize=16) if s is not None]
    arrays = dict(zip(('x','y','guard','live','issued','labels','g','keys'),
                       map(np.asarray,zip(*rows,strict=True)),strict=True))
    assert all(np.isfinite(arrays[k]).all() for k in ('x','y','guard','labels'))
    np.savez(ROOT/(part+'.npz'),**arrays)
    print(part,len(jobs),len(rows),len(set(arrays['g'])),arrays['x'].shape,flush=True)

if __name__=='__main__':
    a,b = list(prior()),list(development())
    assert not set(r['seed'] for _,r,_ in a)&set(r['seed'] for _,r,_ in b)
    collect(a,'curso')
    collect(b,'desarrollo')
