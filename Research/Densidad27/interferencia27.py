"""Prueba adversaria independiente. Iluminar sólo la falange o sólo la punta."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from hashlib import sha256
import sys
import json
import numpy as np
import banco26,observar26
import escenas27
from fisica import remaining

SPLIT='interferencia'
N=96
SEED=27140
BASE=banco26.layers


def design():
    banco26.SPLITS[SPLIT]=SEED,N
    rng=np.random.default_rng(SEED+1)
    cams=np.resize(escenas27.PROFILES,N)
    rng.shuffle(cams)
    for row in banco26.scenes(SPLIT):
        if row['variant']!='limpio':
            continue
        i=row['group']
        d=float(rng.uniform(1.1,7.7))
        strength=float(rng.uniform(.72,1.))
        a=float(rng.uniform(.04,.14))
        for j,name in enumerate(['limpio','falange','punta','nuloLimpio','nuloFalange','nuloPunta']):
            key=sha256(f'irradiance/{SEED}/{i}/{j}'.encode()).hexdigest()[:20]
            yield dict(row,variant=name,control=name.startswith('nulo'),key=key,
                       camera=str(cams[i]),gloss=d if j%3 else None,matched=False,
                       strength=strength,stress=True,rate=1.12,amount=a,noiseSeed=SEED*100000+i*10+j)


def layers(scene,r,t):
    z,xy=BASE(scene,r,t)
    # Redistribuir una fuente sobre la imagen del dedo. Igual geometría en
    # las seis intervenciones. Se trata de iluminación adversaria artificial.
    yy,xx=np.indices(z.shape[1:3])
    x,y=xy*(scene.w/90)
    xx=(xx-x)/19.
    yy=(yy-y)/19.
    mask=z[1,:,:,1]>0
    z[4]=(mask*np.exp(-.5*(xx**2/.48**2+(yy-1.84)**2/.29**2)))[:,:,None]*[.86,1.,1.08]
    z[5]=(mask*np.exp(-.5*(xx**2/.43**2+yy**2/.48**2)))[:,:,None]*[.54,1.,.83]
    return z,xy


def light(t,row):
    b=0. if row['control'] else row['strength']*float(remaining(max(0.,t),row['cfg']['t90'],row['cfg']['shape']))
    f=0. if row['gloss'] is None else row['amount']*10**(-max(t,0)/row['gloss'])
    return b,f if row['variant'].lower().endswith('falange') else 0.,f if row['variant'].lower().endswith('punta') else 0.


def render(job):
    previous=banco26.layers,escenas27.light
    banco26.layers,escenas27.light=layers,light
    try:
        return escenas27.render(job)
    finally:
        banco26.layers,escenas27.light=previous


def make(root):
    folder=root/SPLIT/'clips'
    folder.mkdir(parents=True,exist_ok=False)
    jobs={}
    for r in design():
        jobs.setdefault(r['group'],[]).append(r)
    with ProcessPoolExecutor(5) as pool,(folder.parent/'truth.jsonl').open('x') as f:
        for rows in pool.map(render,((folder,g) for g in jobs.values())):
            for r in rows:
                print(json.dumps(r),file=f,flush=True)


if __name__=='__main__':
    z,a=map(Path,sys.argv[1:3])
    make(z)
    observar26.collect(z,a,SPLIT,N*6,False)
