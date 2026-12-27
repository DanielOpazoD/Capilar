"""Intervenciones emparejadas sobre el T90 y la luz, con control sin recuperación."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import json
import sys

import cv2 as cv
import numpy as np
import banco26,banco28,escenas27,sensores26,observar26
from fisica import remaining

SETS={'ritmos':(29103,360,6),'orientar':(29113,132,10),'intervalo':(29123,84,10),
      'lentos':(29133,240,10),'camaras29':(29143,144,10),'habitual29':(29153,180,7)}
EXAMS=('lentos','camaras29','habitual29')
RANGES=((.84,3.15),(3.15,6.),(6.,7.55),(7.55,9.20))
LIGHTS=('amplia','local','compartida','distinta','pulso','pulsoDoble')
BASE=sensores26.Sensor


class Camera(BASE):
    """Contaminación entre canales y respuesta tonal inéditas."""
    def __init__(self,profile,fps,seed):
        super().__init__(profile,fps,seed)
        self.warm=seed%2==1
        self.crf+=3

    def frame(self,radiance):
        matrix=np.array([[.84,.12,.04],[.09,.86,.05],[.06,.15,.79]],'f')
        z=cv.transform(radiance,matrix)
        z=z*(np.array([1.06,1.,.90] if self.warm else [.91,1.,1.08],'f'))
        y=super().frame(z/(1.+.27*z))
        return np.rint(255.*(y.astype('f')/255.)**(.93 if self.warm else 1.08)).astype('uint8')


def register():
    import datos28
    banco28.SETS.update(SETS)
    datos28.TOTAL.update({s:n*m for s,(_,n,m) in SETS.items()})


def design(s):
    seed,n,m=SETS[s]
    if s=='habitual29':
        escenas27.SETS[s]=SETS[s]
        yield from escenas27.design(s)
        return
    banco28.SETS[s]=SETS[s]
    rng=np.random.default_rng(seed+9)
    laws=np.resize(LIGHTS,n)
    rng.shuffle(laws)
    times=[lo+(hi-lo)*(rng.permutation(n)+rng.random(n))/n for lo,hi in RANGES]
    for row in banco28.design(s):
        if row['variant']!='AA':
            continue
        i=row['group']
        # Cruzar exactamente la misma perturbación con todos los tiempos.
        # No conservar los tiempos de luz ligados a la duración del generador padre.
        a,b=rng.uniform(.74,9.45,2).tolist()
        law=str(laws[i])
        source=dict(row,law=law,lightA=a,lightB=b,matched=False,
                    lightShape=float(rng.uniform(.69,1.83)),shifted=s=='camaras29' or bool(rng.random()<.35),
                    cameraShift=s=='camaras29',center=float(rng.uniform(1.6,7.2)),
                    spread=float(rng.uniform(.22,.76)),peak=float(rng.uniform(.025,.10)),
                    stress=bool(rng.integers(2)))
        # Fuera de distribución, dos leyes cuya fracción pendiente vale 0,10 en T90.
        if s=='camaras29':
            curve=('larga','bifasica')[i%2]
            shape=float(rng.uniform(.90,2.25))
        else:
            curve='base'
            shape=row['cfg']['shape'] if i%3 else float(rng.uniform(.68,1.90))
        ids=list(range(4))
        if s=='ritmos':
            ids.remove(i%4)
        else:
            ids.append(4)
        for pos,idx in enumerate(ids):
            for add in [0,1]:
                j=pos*2+add
                tag=('luz' if add else 'base')+str(idx)
                key=sha256(f'capilar29/{seed}/{i}/{j}'.encode()).hexdigest()[:20]
                yield dict(source,variant=tag,key=key,control=idx==4,slot=idx,lit=bool(add),curve=curve,
                           gloss=a if add else None,noiseSeed=seed*100000+i*10+j,
                           cfg=dict(row['cfg'],shape=shape,t90=float(times[idx%4][i])))


def deficit(t,r):
    c=r['cfg']
    u=max(0.,t)/c['t90']
    if r['curve']=='inicio' and r['equal']:
        # El mismo comienzo hasta 3 s. Deformación cuadrática a partir de
        # allí, con prolongación tangencial desde T90 para no invertir el tiempo.
        T=c['t90']
        d=T-3.
        z=max(t-3.,0.)
        adjust=(1.-T/7.55)/d**2
        u=max(0.,t)/7.55+adjust*(min(z,d)**2+2.*d*max(0.,z-d))
        return float(remaining(u,1.,c['shape']))
    if r['curve']=='variable':
        a,k=r['fraction'],r['fast']
        slow=-np.log((.1-a*np.exp(-k))/(1.-a))
        return a*np.exp(-k*u)+(1.-a)*np.exp(-slow*u)
    if r['curve']=='larga':
        return 1./(1.+9.*u**c['shape'])
    if r['curve']=='bifasica':
        v=.42
        k=-np.log((.1-v*np.exp(-4.0))/(1.-v))
        return v*np.exp(-4.*u)+(1.-v)*np.exp(-k*u**c['shape'])
    return float(remaining(max(0.,t),c['t90'],c['shape']))


def envelope(t,r):
    blood=0. if r['control'] else r['strength']*deficit(t,r)
    if not r['lit']:
        return blood,0.,0.
    law=r['law']
    u=max(t,0.)
    a=float(remaining(u,r['lightA'],r['lightShape']))
    b=float(remaining(u,r['lightB'],r['lightShape']))
    if law=='amplia':
        return blood,a,0.
    top=r['amount']*a
    side=r['amount']*(0. if law=='local' else b if law=='distinta' else a)
    if law.startswith('pulso'):
        def bump(d):
            v=(t-d)/r['spread']
            return r['peak']*(np.exp(-.5*v*v)+(.4*np.exp(-.6*(v-3.8)**2) if law=='pulsoDoble' else 0.))
        top+=bump(r['center'])
        side+=bump(r['center'] if law=='pulso' else 8.8-r['center'])
    return blood,top,side*r['rho']


def render(job):
    old=banco26.layers,escenas27.light,sensores26.Sensor
    r=job[1][0]
    if r['law']!='amplia':
        banco26.layers=banco28.layers
    escenas27.light=envelope
    if r['cameraShift']:
        sensores26.Sensor=Camera
    elif r['shifted']:
        sensores26.Sensor=banco28.Response
    try:
        return escenas27.render(job)
    finally:
        banco26.layers,escenas27.light,sensores26.Sensor=old


def generate(g,s):
    if s=='habitual29':
        escenas27.SETS[s]=SETS[s]
        escenas27.make(g,s)
        print('Generado',s,flush=True)
        return
    clips=g/s/'clips'
    clips.mkdir(exist_ok=False,parents=True)
    jobs={}
    for r in design(s):
        jobs.setdefault(r['group'],[]).append(r)
    with ProcessPoolExecutor(9) as pool,(g/s/'truth.jsonl').open('x') as f:
        for group in pool.map(render,((clips,rows) for rows in jobs.values())):
            for row in group:
                print(json.dumps(row),file=f,flush=True)
    print('Generado',s,len(jobs),flush=True)


if __name__=='__main__':
    g,z=map(Path,sys.argv[1:3])
    for s in sys.argv[4:]:
        _,n,m=SETS[s]
        if sys.argv[3]=='video':
            generate(g,s)
        elif sys.argv[3] in ('cache','seguir'):
            observar26.collect(g,z.parent/'r24',s,n*m,sys.argv[3]=='seguir')
        else:
            raise ValueError('Modo de simulación desconocido')
