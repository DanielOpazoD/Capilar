"""Intervención de visibilidad del reflejo. Todos los lectores permanecen fijos."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import sys
import json
import numpy as np
import banco26,escenas27,interferencia27,observar26
from fisica import remaining

SPLIT='visibilidad'
SEED=27311
N=120
CONFIG=SEED,N,6
TAGS=('local','compartido','distinto')


def design():
    banco26.SPLITS[SPLIT]=SEED,N
    rng=np.random.default_rng(SEED+1)
    cameras=np.resize(escenas27.PROFILES,N)
    rng.shuffle(cameras)
    for row in banco26.scenes(SPLIT):
        if row['variant']!='limpio':
            continue
        i=row['group']
        same=i%2==0
        d=row['cfg']['t90'] if same else float(rng.uniform(.85,7.55))
        other=float(rng.uniform(5.4,7.8) if d<4. else rng.uniform(.92,2.3))
        amount=float(rng.uniform(.033,.145))
        tint=[float(rng.uniform(.28,.92)),1.,float(rng.uniform(.5,1.15))]
        base=dict(row,camera=str(cameras[i]),matched=same,gloss=d,other=other,tint=tint,amount=amount,
                  stress=bool(rng.integers(2)),strength=float(rng.uniform(.67,1.)))
        for j in range(6):
            key=sha256(f'visible/{SEED}/{i}/{j}'.encode()).hexdigest()[:20]
            yield dict(base,variant=TAGS[j%3]+('Nulo' if j>=3 else ''),control=j>=3,key=key,
                       noiseSeed=SEED*100000+i*10+j)


def layers(scene,row,t):
    z,xy=interferencia27.layers(scene,row,t)
    # Conservar la forma inicial, imponer el mismo color a ambas fuentes.
    z[4:6]=z[4:6,:,:,1:2].copy()*row['tint']
    return z,xy


def light(t,r):
    u=max(0.,t)
    shape=r['cfg']['shape']
    b=0. if r['control'] else r['strength']*float(remaining(u,r['cfg']['t90'],shape))
    spot=r['amount']*float(remaining(u,r['gloss'],shape))
    if r['variant'].startswith('local'):
        shaft=0.
    elif r['variant'].startswith('compartido'):
        shaft=spot
    else:
        shaft=r['amount']*float(remaining(u,r['other'],shape))
    return b,shaft,spot


def render(job):
    orig=banco26.layers,escenas27.light
    banco26.layers,escenas27.light=layers,light
    try:
        return escenas27.render(job)
    finally:
        banco26.layers,escenas27.light=orig


def make(z,a):
    folder=z/SPLIT/'clips'
    folder.mkdir(parents=True,exist_ok=False)
    jobs={}
    for r in design():
        jobs.setdefault(r['group'],[]).append(r)
    with ProcessPoolExecutor(7) as pool,(folder.parent/'truth.jsonl').open('x') as f:
        for rows in pool.map(render,((folder,g) for g in jobs.values())):
            for r in rows:
                print(json.dumps(r),file=f,flush=True)
    observar26.collect(z,a,SPLIT,N*6,False)


if __name__=='__main__':
    z,a,b,w=map(Path,sys.argv[1:5])
    make(z,a)
    import preparar27b,fuente27
    escenas27.SETS[SPLIT]=CONFIG
    preparar27b.prepare(z,w,b,SPLIT)
    fuente27.run(z,SPLIT)
