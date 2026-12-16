"""Un muestreo por archivo. Conserva la geometría de los laboratorios 24 y 25."""
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
import sys
import time

import cv2 as cv
import joblib
import numpy as np
from leer import sample
from extraer import traces
from campo import contact_order
from muestreo24 import patches,pose_estimate
import lector24
from banco30 import SETS

cv.setNumThreads(1)


@lru_cache(maxsize=2)
def pose(root):
    return joblib.load(root/'pose.joblib')


def observe(path,model):
    # Los archivos anteriores están congelados por sus manifiestos. Reunir
    # aquí los dos grupos de medidas sin cambiar las referencias históricas.
    return observe_samples(sample(path),model)


def observe_samples(frames,model,*,anchor=None):
    t,im,seed,fps=frames
    z=traces(t,im,seed,fps,contact=contact_order,anchor=anchor)
    if z is None:
        return {}
    r,_,_,_,_,x,y=z['geometry']
    angle=pose_estimate(model,im[-1],(int(x),int(y),r))
    _,_,roll,dx,dy=angle
    keep=(z['t']>=.16)&(z['q']>.95)
    out=dict(pose=angle,tip=np.array([x,y,r]))
    if keep.sum()<24:
        return out
    frames=im[-len(keep):][keep]
    u,v=z['u'][keep],z['v'][keep]
    a,b=np.meshgrid(np.linspace(-.51,.51,5),np.linspace(-.48,.48,5))
    for name,ox,oy,rot in [('aligned',dx,dy,roll),('central',0,.13,0)]:
        out[name]=patches(frames,u+ox*r,v+oy*r,r,rot,a.ravel(),b.ravel())
    a,b=np.meshgrid(np.linspace(-.76,.76,9),[1.36,1.79,2.2,2.62])
    shaft=patches(frames,u,v,r,roll,a.ravel(),b.ravel())
    bg=cv.resize(frames[:,:10].reshape(-1,90,3),(1,len(frames)),interpolation=cv.INTER_AREA)
    out.update(t=z['t'][keep],shaft=shaft,background=bg[:,0,::-1],onset=z['onset'],
               xy=np.column_stack([u,v]),quality=z['q'][keep],fps=fps)
    return out


def init(root):
    global MODEL
    MODEL=pose(root)
    lector24.init(root)


def cache(job):
    src,dest=job
    data=observe(src,MODEL)
    prev=lector24.read(data,lector24.MODEL,lector24.ANGULAR,lector24.GATE,True)
    with (dest/(src.stem+'.npz')).open('xb') as f:
        np.savez(f,**data,baseline=prev.get('adapted') or np.nan,
                 vote=prev.get('vote',0.),digest=sha256(src.read_bytes()).hexdigest())


def collect(b,s,follow=False):
    _,n,m=SETS[s]
    src=b/s
    dest=src/'cache'
    dest.mkdir(parents=True,exist_ok=False)
    done=set()
    stop=time.monotonic()+1800
    with ProcessPoolExecutor(6,initializer=init,initargs=(b.parent/'r24',)) as pool:
        while len(done)<n*m:
            f=src/'truth.jsonl'
            keys=[json.loads(line)['key'] for line in f.read_bytes().split(b'\n')[:-1]] if f.exists() else []
            if (len(keys)<n*m and not follow) or len(set(keys))!=len(keys) or len(keys)>n*m:
                raise ValueError('Índice incorrecto')
            if time.monotonic()>stop:
                raise TimeoutError('Generación incompleta')
            todo=sorted(set(keys)-done)
            if len(todo)<24 and len(keys)<n*m:
                time.sleep(1)
                continue
            list(pool.map(cache,((src/'clips'/(k+'.mp4'),dest) for k in todo),chunksize=2))
            done.update(todo)
    print('Observado',s,len(done),flush=True)


if __name__=='__main__':
    for s in sys.argv[3:]:
        collect(Path(sys.argv[1]),s,sys.argv[2]=='seguir')
