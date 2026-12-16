"""Segunda iteración. Focos de distintos colores y tamaños sobre la yema."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import json
import sys
import numpy as np
import banco26,observar26,escenas27
from fisica import remaining

SETS={'focos':(27210,320,2),'umbral':(27220,144,3),'reto':(27230,240,3)}
BASE=banco26.layers


def design(split):
    seed,n,m=SETS[split]
    banco26.SPLITS[split]=(seed,n)
    rng=np.random.default_rng(seed+1)
    profiles=np.resize(escenas27.PROFILES,n)
    rng.shuffle(profiles)
    for row in banco26.scenes(split):
        if row['variant']!='limpio':
            continue
        i=row['group']
        # El reto incluye una mancha supergaussiana y colores fuera del intervalo aprendido.
        outside=split=='reto' and i%2==0
        a=float(rng.uniform(.025,.16))
        tint=[float(rng.uniform(.12 if outside else .28,1.05)),1.,float(rng.uniform(.3,1.4 if outside else 1.15))]
        d=float(rng.uniform(.9,8.))
        same=bool((i//2)%2)
        if same:
            d=row['cfg']['t90']
        pos=rng.uniform(-.27,.27,2).tolist()
        widths=rng.uniform(.31,.70,2).tolist()
        # El ángulo sólo controla la forma del foco y no contiene el T90.
        base=dict(row,camera=str(profiles[i]),matched=same,stress=bool(rng.integers(2)),
                  tilt=float(rng.uniform(-1.,1.)),tint=tint,widths=widths,offset=pos,amount=a,
                  power=1.7 if outside else 1.,outside=outside,strength=float(rng.uniform(.65,1.)))
        for j,tag in enumerate(['foco','nulo','limpio'][:m]):
            key=sha256(f'spotlight/{seed}/{i}/{tag}'.encode()).hexdigest()[:20]
            yield dict(base,variant=tag,control=tag=='nulo',gloss=d if j<2 else None,
                       key=key,noiseSeed=seed*100000+i*10+j)


def layers(scene,row,t):
    z,xy=BASE(scene,row,t)
    yy,xx=np.indices(z.shape[1:3])
    x,y=xy*(scene.w/90)
    xx=(xx-x)/19.-row['offset'][0]
    yy=(yy-y)/19.-row['offset'][1]
    a,b=row['widths']
    c,s=np.cos(row['tilt']),np.sin(row['tilt'])
    r=((xx*c+yy*s)/a)**2+((yy*c-xx*s)/b)**2
    mask=z[1,:,:,1]>0
    z[4]=(mask*np.exp(-.5*r**row['power']))[:,:,None]*row['tint']
    return z,xy


def light(t,row):
    b,g,_=escenas27_default(t,row)
    return b,row['amount']*g,0.


escenas27_default=escenas27.light


def render(job):
    orig=banco26.layers,escenas27.light
    banco26.layers,escenas27.light=layers,light
    try:
        return escenas27.render(job)
    finally:
        banco26.layers,escenas27.light=orig


def make(z,a,split):
    folder=z/split/'clips'
    folder.mkdir(parents=True,exist_ok=False)
    jobs={}
    for r in design(split):
        jobs.setdefault(r['group'],[]).append(r)
    with ProcessPoolExecutor(7) as pool,(folder.parent/'truth.jsonl').open('x') as f:
        for rows in pool.map(render,((folder,g) for g in jobs.values())):
            for r in rows:
                print(json.dumps(r),file=f,flush=True)
    _,n,m=SETS[split]
    observar26.collect(z,a,split,n*m,False)


if __name__=='__main__':
    for s in sys.argv[3:]:
        make(Path(sys.argv[1]),Path(sys.argv[2]),s)
