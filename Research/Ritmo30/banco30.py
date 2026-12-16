"""Intervenciones sobre el final del relleno independientes de la iluminación."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import json
import sys

import numpy as np
import banco29,escenas27

SETS={'forma30':(30121,420,8),'elige30':(30131,132,8),'cal30':(30141,120,8),
      'mezcla30':(30151,144,10),'habitual30':(30161,144,7),'final30':(30171,120,8),
      'camara30':(30181,120,10),'negativos30':(30191,120,6)}
TEST=tuple(SETS)[3:]
OLD=banco29.deficit


def register():
    banco29.SETS.update(SETS)
    banco29.register()


def design(s):
    register()
    seed,n,m=SETS[s]
    if s=='habitual30':
        escenas27.SETS[s]=SETS[s]
        # escenas27.make localiza la lámpara después del diseño inicial.
        # Replicar esa intervención sólo al reconstruir el diseño esperado.
        for r in escenas27.design(s):
            if r['variant']=='ceroLocal':
                r['source']=dict(r['source'],x=.02,y=-.01,rough=.085,level=.55)
            yield r
        return
    rng=np.random.default_rng(seed+17)
    for r in banco29.design(s):
        if r['variant']!='base0':
            continue
        i=r['group']
        shared=s=='final30' or (m==8 and i%3==0)
        if m==10:
            limits=[(.85,3.),(3.,6.),(6.,7.55),(7.55,9.4)]
        elif shared:
            limits=[(3.8,5.7),(6.,7.45),(7.95,9.9)]
        else:
            limits=[(.78,3.2),(3.2,5.95),(6.,9.6)]
        times=[float(rng.uniform(a,b)) for a,b in limits]
        knot=float(rng.uniform(2.45,3.35) if s=='final30' else rng.uniform(.85,2.40))
        pivot=float(rng.uniform(5.2,8.65))
        if s=='camara30':
            curve=('bifasica','larga')[i%2]
            shape=float(rng.uniform(1.05,2.03))
        else:
            curve='variable' if i%5==2 else 'base'
            shape=float(r['cfg']['shape'])
        source=dict(r,curve=curve,shared=shared,knot=knot,pivot=pivot,
                    fraction=float(rng.uniform(.30,.78)),fast=float(rng.uniform(3.7,7.3)),
                    cameraShift=s=='camara30',shifted=s=='camara30' or r['shifted'],
                    turnClock='hermite' if s=='final30' else 'racional')
        for j in range(m):
            slot=j//2
            ctrl=s=='negativos30' or slot==m//2-1
            lit=bool(j%2)
            extra={}
            if s=='negativos30':
                lit=j>0
                extra=dict(law=('local','local','compartida','distinta','pulso','pulsoDoble')[j],
                           center=float(rng.uniform(1.,6.8)),lightA=float(rng.uniform(1.,9.8)),
                           amount=float(rng.uniform(.04,.175)))
            tag=('control' if ctrl else 'senal')+str(j)
            key=sha256(f'capilar30/{seed}/{i}/{j}'.encode()).hexdigest()[:22]
            yield dict(source,variant=tag,key=key,slot=slot,control=ctrl,lit=lit,noiseSeed=seed*100000+i*10+j,
                       gloss=extra.get('lightA',r['lightA']) if lit else None,
                       cfg=dict(r['cfg'],shape=shape,t90=times[slot%len(times)]),**extra)


def deficit(t,r):
    if not r['shared']:
        return OLD(t,r)
    # Las dos leyes son continuas y con derivada positiva. A T90 se llega
    # exactamente a la fase normalizada 1. El examen emplea otra curvatura.
    c=r['cfg']
    pivot,knot,T=r['pivot'],r['knot'],c['t90']
    if t<=knot:
        u=max(0.,t)/pivot
    else:
        x=(t-knot)/(T-knot)
        k=(T-knot)/(pivot-knot)
        if r['turnClock']=='racional':
            f=k*x/(1+(k-1)*x) if x<=1 else 1+(x-1)/k
        else:
            # La derivada mínima en [0, 1] es positiva si 0 < k < 4.
            if not 0.<k<4.:
                raise ValueError('Transición de Hermite no monótona')
            f=x+(k-1)*x*max(1-x,0.)**2
        u=knot/pivot+(1-knot/pivot)*f
    return OLD(float(u*T),r)


def render(job):
    banco29.deficit=deficit
    try:
        return banco29.render(job)
    finally:
        banco29.deficit=OLD


def generate(b,s):
    if s=='habitual30':
        escenas27.SETS[s]=SETS[s]
        escenas27.make(b,s)
        return
    folder=b/s/'clips'
    folder.mkdir(exist_ok=False,parents=True)
    jobs={}
    for r in design(s):
        jobs.setdefault(r['group'],[]).append(r)
    with ProcessPoolExecutor(9) as pool,(folder.parent/'truth.jsonl').open('x') as out:
        for pack in pool.map(render,((folder,group) for group in jobs.values())):
            for r in pack:
                print(json.dumps(r,allow_nan=False),file=out,flush=True)


if __name__=='__main__':
    for s in sys.argv[2:]:
        generate(Path(sys.argv[1]),s)
        print('Generado',s,flush=True)
