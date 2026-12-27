"""Experimento de atribución adicional, independiente. Desactivar causas antes de la óptica y del códec."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json,os
import numpy as np
from banco62 import ROOT,setup,schedule,render,pool_init,observe

SETS=('intacto','sinReflejo','sinGiro','ambosFuera')
HANDS=range(1817001,1817025)

def generate(seed):
    cfg,hand=setup('estres',seed)
    for j,(kind,y,v,bound) in enumerate(schedule('estres',seed)):
        if j not in (3,4,5,6,7,9,10,11):continue
        curves=[]
        for k,name in enumerate(SETS):
            folder=ROOT/'pares'/name
            folder.mkdir(parents=True,exist_ok=True)
            key=sha256(f'62/{seed}/{j}/{name}'.encode()).hexdigest()[:24]
            c=dict(cfg,key=key,law61=kind,goal=y,virtual=v,limit61=bound)
            if k&1:c.update(shine62=0.,sweep=0.,spec=False)
            if k&2:c.update(tilt=0.,depth62=0.)
            rec,cam,truth=render(folder,hand,c)
            curves.append(truth[1])
            assert np.array_equal(curves[0],curves[-1])
            if k&1:assert not max(cam.shine)
            if k&2:assert max(cam.drift)<1.e-3
            d,reason=observe(folder/(key+'.mp4'))
            if d:
                np.savez(folder/(key+'.npz'),**{a:d[a] for a in ('x','q','support','rest')})
            row=dict(seed=seed,key=key,j=j,sha=rec['sha256'],T=y,kind=kind,start=c['start'],reason=reason,
                     at=d['at'] if d else None,onset=d['onset'] if d else None)
            (folder/f'{seed}-{j}.json').write_text(json.dumps(row))
    return seed

def load_arm(name):
    folder=ROOT/'pares'/name
    rows=[json.loads(p.read_text()) for p in sorted(folder.glob('*.json'))]
    assert len(rows)==len(HANDS)*8
    ids=[i for i,r in enumerate(rows) if r['reason']=='ok']
    data=[]
    for i in ids:
        with np.load(folder/(rows[i]['key']+'.npz'),allow_pickle=False) as z:data.append(dict(z))
    return rows,dict(index=np.array(ids),**{k:np.stack([z[k] for z in data]) for k in data[0]})

if __name__=='__main__':
    with ProcessPoolExecutor(int(os.getenv('NCPU','3')),initializer=pool_init) as p:
        for s in p.map(generate,HANDS):print(s,flush=True)
