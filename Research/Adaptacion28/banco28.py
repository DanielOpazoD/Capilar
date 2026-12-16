"""Intercambio factorial de relojes del pulpejo y la falange."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import json
import sys

import cv2 as cv
import numpy as np
import banco26,escenas27,observar26,sensores26
from fisica import remaining

SETS={'aprende':(28101,300,6),'ajuste':(28111,108,5),'escala':(28121,96,3),
      'ciego':(28131,240,8),'cambio':(28141,120,8),'general':(28151,180,7)}
TEST=('ciego','cambio','general')
PAIRS=('AA','AB','BA','BB')
SURFACE=banco26.layers
SENSOR=sensores26.Sensor


class Response(SENSOR):
    """Curva y mezcla de color distintas de las del entrenamiento."""
    def __init__(self,profile,fps,seed):
        super().__init__(profile,fps,seed)
        self.power=.83+.30*(seed%31)/30.
        self.crf+=2

    def frame(self,radiance):
        mixing=np.array([[.89,.09,.02],[.07,.88,.05],[.04,.11,.85]],'f')
        r=cv.transform(radiance,mixing)
        frame=super().frame(r/(1+.36*r))
        return np.rint(255*(frame.astype('f')/255.)**self.power).astype('uint8')


def design(split):
    seed,n,m=SETS[split]
    if split=='general':
        escenas27.SETS[split]=SETS[split]
        yield from escenas27.design(split)
        return
    banco26.SPLITS[split]=seed,n
    rng=np.random.default_rng(seed+1)
    cameras=np.resize(escenas27.PROFILES,n)
    rng.shuffle(cameras)
    # Mismas marginales de tiempo para AA, AB, BA y BB dentro de cada escena.
    for r in banco26.scenes(split):
        if r['variant']!='limpio':
            continue
        i=r['group']
        t=r['cfg']['t90']
        a=t if i%2==0 else float(rng.uniform(.84,7.64))
        b=float(rng.uniform(.84,7.64))
        if abs(a-b)<.65 and i%3:
            b=float(rng.uniform(5.7,7.64) if a<4 else rng.uniform(.84,2.5))
        h=r['cfg']['shape'] if i%2==0 else float(rng.uniform(.72,1.72))
        amount=float(rng.uniform(.026,.145))
        outside=split=='cambio'
        tint=[float(rng.uniform(.19 if outside else .34,1.09)),1.,float(rng.uniform(.45,1.22))]
        data=dict(r,lightA=a,lightB=b,lightShape=h,camera=str(cameras[i]),matched=i%2==0,
                  amount=amount,rho=float(rng.uniform(.55,1.26)),tint=tint,shifted=outside,
                  stress=bool(rng.integers(2)),strength=float(rng.uniform(.66,1.)),
                  widths=rng.uniform([.32,.34,.38,.26],[.62,.65,.69,.54]).tolist(),
                  position=rng.uniform([-.25,-.21,-.23,1.58],[.25,.21,.23,2.11]).tolist())
        tags=[*PAIRS,'A0','00','AA_n','AB_n']
        if split=='aprende':
            tags=[*PAIRS,('A0','00','0B')[i%3],('AA_n','AB_n','A0_n')[i%3]]
        if split=='ajuste':
            tags=[*PAIRS,('00','A0','BB_n','BA_n')[i%4]]
        if split=='escala':
            tags=[('AA','BB')[i%2],('AB','BA')[i%2],('A0','00')[i%2]]
        for j,tag in enumerate(tags):
            key=sha256(f'capilar28/{seed}/{i}/{j}'.encode()).hexdigest()[:20]
            yield dict(data,key=key,variant=tag,control=tag.endswith('_n'),
                       noiseSeed=seed*100000+i*10+j,gloss={'A':a,'B':b,'0':None}[tag[0]])


def envelope(t,row):
    u=max(0.,t)
    cfg=row['cfg']
    blood=0. if row['control'] else row['strength']*float(remaining(u,cfg['t90'],cfg['shape']))
    def f(key):
        if key=='0':
            return 0.
        d=row['light'+key]
        return row['amount']*float(remaining(u,d,row['lightShape']))
    i,j=row['variant'][:2]
    return blood,f(i),row['rho']*f(j)


def layers(scene,r,t):
    z,xy=SURFACE(scene,r,t)
    yy,xx=np.indices(z.shape[1:3])
    x,y=xy*(scene.w/90)
    xx=(xx-x)/19.
    yy=(yy-y)/19.
    # El primer lóbulo especular original identifica la superficie del dedo.
    mask=z[4,:,:,1]>0
    for i in (0,1):
        a,b=r['widths'][2*i:2*i+2]
        dx,dy=r['position'][2*i:2*i+2]
        h,k=(xx-dx)/a,(yy-dy)/b
        if r['shifted']:
            # Forma asimétrica y movimiento adicional de la fuente en la réplica.
            h=h+.26*k+.18*np.sin(t*1.72)
            radius=(h*h+k*k)**1.52
        else:
            radius=h*h+k*k
        z[4+i]=(mask*np.exp(-.5*radius))[:,:,None]*r['tint']
    return z,xy


def render(job):
    old=banco26.layers,escenas27.light,sensores26.Sensor
    banco26.layers,escenas27.light=layers,envelope
    if job[1][0]['shifted']:
        sensores26.Sensor=Response
    try:
        return escenas27.render(job)
    finally:
        banco26.layers,escenas27.light,sensores26.Sensor=old


def generate(h,split):
    if split=='general':
        escenas27.SETS[split]=SETS[split]
        escenas27.make(h,split)
        return
    folder=h/split/'clips'
    folder.mkdir(parents=True,exist_ok=False)
    jobs={}
    for r in design(split):
        jobs.setdefault(r['group'],[]).append(r)
    with ProcessPoolExecutor(9) as pool,(folder.parent/'truth.jsonl').open('x') as f:
        for rows in pool.map(render,((folder,g) for g in jobs.values())):
            for r in rows:
                print(json.dumps(r),file=f,flush=True)
    print('generado',split,len(jobs),flush=True)


if __name__=='__main__':
    root,prior=map(Path,sys.argv[1:3])
    for s in sys.argv[4:]:
        _,n,m=SETS[s]
        if sys.argv[3]=='video':
            generate(root,s)
        elif sys.argv[3] in ('cache','seguir'):
            observar26.collect(root,prior,s,n*m,sys.argv[3]=='seguir')
        else:
            raise ValueError('Modo de producción desconocido')
