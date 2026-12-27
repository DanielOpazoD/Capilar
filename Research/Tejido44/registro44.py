"""Referencia indeformable de la primera visita. Solo se lee lo recibido hasta cada instante."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
import os
import sys
import time
import cv2 as cv
import numpy as np
import torch
from banco44 import ROOT,IDS,TICKS
from extraer33 import read_patch,decode,sampled,anatomy,BUILD
from observar36 import supported
from inferir37 import initial_frame

cv.setNumThreads(1)
CLOCK = np.arange(2,367,dtype=float)/10.


def anchor(t,small):
    for tick in TICKS:
        if t[-1]+1.e-7<tick:
            break
        n = np.searchsorted(t,tick+1.e-7,side='right')
        try:
            o,reason,stats = anatomy(sampled(t[:n],small[:n]),BUILD/'r32',eligible=supported)
        except (ValueError,cv.error,IndexError):
            continue
        if reason or not o:
            continue
        onset = float(o['onset'])
        j = np.argmin(abs(o['t']-.85))
        r = float(o['tip'][2])
        k = int(np.argmin(abs(t[:n]-onset-o['t'][j])))
        origin = o['xy'][j].astype(float)
        offset = np.asarray(o['pose'][3:5])*r
        initial = int(np.argmin(abs(o['t']-.65)))
        meta = dict(at=tick,onset=onset,contact=(o['xy'][initial]+offset).tolist(),
                    origin=origin.tolist(),radius=r,pose=np.asarray(o['pose']).tolist(),
                    first=float(o['t'][0]),index=k,**{key:float(v) for key,v in stats.items()})
        return meta
    return None


def sites(m):
    # Dos bordes y cuatro filas de falange, separados del área central que palidece.
    u,v = np.meshgrid([-.78,-.48,.48,.78],[.65,1.12,1.66,2.08])
    c = np.cos(np.deg2rad(m['pose'][2]))
    s = np.sin(np.deg2rad(m['pose'][2]))
    points = np.column_stack((u.ravel(),v.ravel()))@np.array([[c,s],[-s,c]])
    points = m['origin']+m['radius']*points
    inside = np.all((points>=4)&(points<[86,156]),axis=1)
    return points[inside].astype('f')


def displacement(ref,frame,points,r):
    if len(points)<5:
        return np.zeros(2),0.,99.
    half = int(np.clip(round(r*.32),3,8))
    options = dict(winSize=(2*half+1,2*half+1),maxLevel=1,
                   criteria=(cv.TERM_CRITERIA_EPS|cv.TERM_CRITERIA_COUNT,12,.03))
    nxt,seen,err = cv.calcOpticalFlowPyrLK(ref,frame,points,None,**options)
    prev,back,_ = cv.calcOpticalFlowPyrLK(frame,ref,nxt,None,**options)
    ok = (seen[:,0]>0)&(back[:,0]>0)&(err[:,0]<28.)
    ok &= (np.linalg.norm(prev-points,axis=1)<1.)&(np.linalg.norm(nxt-points,axis=1)<max(6.,.65*r))
    if ok.sum()<4:
        return np.zeros(2),0.,99.
    z = (nxt-points)[ok]
    mid = np.median(z,0)
    d = np.linalg.norm(z-mid,axis=1)
    good = d<max(1.,.10*r)
    if good.sum()<4:
        return np.zeros(2),0.,99.
    return np.median(z[good],axis=0),float(good.sum()/len(points)),float(np.median(d)/r)


def trajectory(t,small,precise,m):
    # El muestreo no adelanta la visibilidad detectada. Una nueva muestra entra
    # a partir de su marca temporal real. Se excluyen huecos sin interpolarlos.
    target = CLOCK+m['onset']
    j = np.searchsorted(t,target).clip(1,len(t)-1)
    idx = j-(abs(t[j-1]-target)<=abs(t[j]-target))
    ok = (abs(t[idx]-target)<=.052)&(t[idx]>=m['onset']+m['first']-1.e-7)
    idx = np.unique(idx[ok])
    ref = cv.cvtColor(small[m['index']],cv.COLOR_BGR2GRAY)
    points = sites(m)
    r = m['radius']
    results = [displacement(ref,cv.cvtColor(small[k],cv.COLOR_BGR2GRAY),points,r) for k in idx]
    delta,support,spread = map(np.asarray,zip(*results))
    pos = (m['origin']+delta).astype('f')
    o = dict(pose=m['pose'],tip=[0.,0.,r])
    rgb = read_patch(precise[idx],pos,o).astype('f')/255.
    return dict(at=t[idx],rgb=rgb,delta=delta.astype('f'),support=support.astype('f'),
                spread=spread.astype('f'))


def read(t,small,precise,rest):
    m = anchor(t,small)
    if not m:
        return None
    tr = trajectory(t,small,precise,m)
    return dict(m=m,rest=rest,**tr)


def load(name,r):
    with np.load(ROOT/name/'registro'/(r['key']+'.npz'),allow_pickle=False) as f:
        if 'm' not in f:
            return None
        return dict(m=json.loads(str(f['m'])),**{k:f[k] for k in f.files if k!='m'})


def job(item):
    torch.set_num_threads(1)
    name,seed = item
    base = ROOT/name
    for r in json.loads((base/'manos'/f'{seed}.json').read_text()):
        path = base/'registro'/(r['key']+'.npz')
        if path.exists():
            continue
        file = base/'clips'/(r['key']+'.mp4')
        assert sha256(file.read_bytes()).hexdigest()==r['sha256']
        t,small,precise = decode(file)
        assert len(t)==round((r['start']+r['length'])*r['fps'])
        rec = read(t,small,precise,initial_frame(file))
        if rec:
            rec['m'] = json.dumps(rec['m'],allow_nan=False)
        with path.with_suffix('.part').open('wb') as fp:
            np.savez(fp,**(rec or {}))
        path.with_suffix('.part').replace(path)


if __name__=='__main__':
    with ProcessPoolExecutor(int(os.getenv('NCPU','8'))) as pool:
        for name in sys.argv[1:]:
            base = ROOT/name
            (base/'registro').mkdir(exist_ok=True,parents=True)
            start = time.monotonic()
            while len(list((base/'manos').glob('*.json')))<len(IDS[name]):
                if time.monotonic()-start>1500:
                    raise TimeoutError(name)
                time.sleep(2)
            for i,_ in enumerate(pool.map(job,((name,s) for s in IDS[name])),1):
                if i%24==0 or i==len(IDS[name]):
                    print(name,i,len(IDS[name]),round(time.monotonic()-start,1),flush=True)
