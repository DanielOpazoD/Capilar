"""Ubicación del centro y de los 25 puntos durante toda la trayectoria admitida."""
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
import sys,os,json
import numpy as np
import torch
from huella47 import grid
from simular33 import motion
from espacial44 import Independent
from banco45 import load_track
from examen48 import ROOT,read,sealed,SETS,save
from observar48 import field,checkpoint

def audit(scene,r):
    z = load_track(ROOT/r['source']/(r['key']+'.npz'))
    end = checkpoint(z)
    if end is None:
        return
    v = field(z,end)
    if not v:
        return
    ix = np.concatenate(v['rows'])
    t = z['at'][ix]-r['start']
    loc = grid(z['m'],np.zeros(2))[:25]
    xy = loc[None]+z['delta'][ix,None]-motion(t,r)[:,None]
    i,j = np.moveaxis(np.floor((xy+.5)*r['width']/90.).astype(int),-1,0)
    y,x = scene.owner.shape
    inside = (i>=0)&(j>=0)&(i<x)&(j<y)
    owners = np.full(i.shape,-1)
    owners[inside] = scene.owner[j[inside],i[inside]]
    inner = np.array([6,7,8,11,12,13,16,17,18])
    target = owners==scene.target
    neighbor = (owners>=0)&~target
    # Centro geométrico de contacto frente al centro de presión simulado.
    distance = np.linalg.norm(xy[:,12]-r['center'],axis=1)
    return dict(key=r['key'],n=r['n'],glove=r['glove'],issued=bool(r['predictions']['48']['value']),
        recovered=r['predictions']['48']['reason']=='huella 48',frames=len(ix),
        samples=int(owners.size),correct=int(target.sum()),other=int(neighbor.sum()),
        innerCorrect=int(target[:,inner].sum()),innerOther=int(neighbor[:,inner].sum()),
        center=int(target[:,12].sum()),otherCenter=int(neighbor[:,12].sum()),
        wander=float(np.max(np.linalg.norm(xy[:,12]-xy[0,12],axis=1))),distance=float(np.median(distance)))

def worker(items):
    torch.set_num_threads(1)
    scene = Independent(items[0])
    assert all(r['target']==scene.target and r['n']==scene.n for r in items)
    return [a for r in items if (a:=audit(scene,r)) is not None]

def summary(rows):
    if not rows:
        return dict(n=0)
    return dict(n=len(rows),**{k:sum(r[k] for r in rows) for k in ('frames','samples','correct','other','innerCorrect','innerOther','center','otherCenter')},
           always=sum(r['center']==r['frames'] for r in rows),anyOther=sum(r['other']>0 for r in rows),
           innerAny=sum(r["innerOther"]>0 for r in rows),
           centerOther=sum(r['otherCenter']>0 for r in rows),
           distance=float(np.median([r['distance'] for r in rows])),
           wander90=float(np.quantile([r['wander'] for r in rows],.9)))

if __name__=='__main__':
    sealed()
    for name in sys.argv[1:] or SETS:
        hands = defaultdict(list)
        for r in read(name):
            hands[r['seed']].append(r)
        with ProcessPoolExecutor(int(os.getenv('NCPU','6'))) as pool:
            data = [p for sub in pool.map(worker,hands.values(),chunksize=3) for p in sub]
        save(ROOT/(name+'-anatomia.json'),data)
        print(name,summary(data),flush=True)
