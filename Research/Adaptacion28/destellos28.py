"""Desafío de transferencia. Igual decaimiento de fondo, destellos a distintos tiempos."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import json
import sys
import numpy as np
import banco28,observar26,datos28,replica28

SETS={'destellos':(28401,144,6),'repuntes':(28411,168,6)}
ORIGINAL=banco28.envelope


def register():
    replica28.register()
    banco28.SETS.update(SETS)
    datos28.TOTAL.update({s:n*m for s,(_,n,m) in SETS.items()})


def design(split):
    register()
    seed,n,_=SETS[split]
    rng=np.random.default_rng(seed+1_000)
    change=np.arange(n)%2==0
    rng.shuffle(change)
    for r in banco28.design(split):
        tag=r['variant']
        if tag in ('00','A0'):
            continue
        if tag=='AA':
            i=r['group']
            centers=list(rng.uniform([1.45,4.20],[3.30,6.90]))
            rng.shuffle(centers)
            width=float(rng.uniform(.23,.62))
            amplitude=float(rng.uniform(.036,.102))
            skew=1. if split=='destellos' else float(rng.uniform(1.1,2.65))
            delay=float(rng.uniform(1.40,2.70))
        yield dict(r,lightB=r['lightA'],gloss=r['lightA'],bumpA=float(centers[0]),bumpB=float(centers[1]),
                   width=width,peak=amplitude,skew=skew,delay=delay,shifted=bool(change[i]),
                   echo=split=='repuntes')


def envelope(t,r):
    blood,a,b=ORIGINAL(t,r)
    def flash(key):
        u=t-r['bump'+key]
        w=r['width']
        shape=np.exp(-.5*(u/(w if u<0 else w*r['skew']))**2)
        if r['echo']:
            shape+=.40*np.exp(-.5*((u-r['delay'])/(.85*w))**2)
        return r['peak']*float(shape)
    return blood,a+flash(r['variant'][0]),b+r['rho']*flash(r['variant'][1])


def render(job):
    banco28.envelope=envelope
    try:
        return banco28.render(job)
    finally:
        banco28.envelope=ORIGINAL


def make(h,s):
    folder=h/s/'clips'
    folder.mkdir(parents=True,exist_ok=False)
    jobs={}
    for r in design(s):
        jobs.setdefault(r['group'],[]).append(r)
    with ProcessPoolExecutor(8) as pool,(folder.parent/'truth.jsonl').open('x') as f:
        for group in pool.map(render,((folder,g) for g in jobs.values())):
            for r in group:
                print(json.dumps(r),file=f,flush=True)
    print(s,len(jobs),flush=True)


if __name__=='__main__':
    h,z=map(Path,sys.argv[1:3])
    register()
    for s in sys.argv[4:]:
        _,n,m=SETS[s]
        if sys.argv[3]=='video':
            make(h,s)
        elif sys.argv[3] in ('seguir','cache'):
            observar26.collect(h,z.parent/'r24',s,n*m,sys.argv[3]=='seguir')
        elif sys.argv[3]=='leer':
            replica28.prepare(h,z,s)
        else:
            raise ValueError('Modo desconocido')
