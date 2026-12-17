"""Nuevos MP4 pareados por mano. La verdad continua procede de la masa del pulpejo."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import os,sys,time,json
from unittest.mock import patch
import numpy as np
from scipy.optimize import brentq
from cruce import original,sim,pool_init
from candidato60 import visit,decide
from elegido60 import tag

ROOT=Path(__file__).resolve().parents[2]/'build/r61'
SETS=dict(entrena=(1711001,320),ajuste=(1712001,80),examen=(1713001,120),estres=(1714001,64),replica=(1715001,100))

def field(hand,r,t):
    _,ix,w,_,_=original(hand,r,t)
    m=np.bincount(ix,weights=w,minlength=13)
    lag=r['delay54']*np.arange(13)/12.
    kind=r['law61']
    def deficit(s,scale):
        u=np.maximum(0.,np.asarray(s)[...,None]-lag)/scale
        if kind=='doble':
            return .6*10.**(-u/.45)+.4*10.**(-u/1.9)
        if kind=='pausa':
            u=u-np.clip(u-.41,0.,.30)
        return 10.**(-u**r['power61'])
    goal=r['goal']
    if kind=='nulo':
        y=np.zeros((len(t),13))
    else:
        z=goal or r['virtual']
        tau=brentq(lambda v:float(deficit(z,v)@m)-.10,.001,60.)
        assert abs(float(deficit(z,tau)@m)-.10)<1.e-8
        y=deficit(t,tau)
        if kind=='detenido':
            y=np.maximum(y,r['limit61'])
        if kind=='parcial':
            y=r['limit61']+(1.-r['limit61'])*y
    d=y@m
    if goal:
        assert abs(np.interp(goal,t,d)-.1)<.002 and np.all(np.diff(d)<1.e-7)
    elif kind!='nulo':
        assert d.min()>.10
    return y,ix,w,d,goal

def schedule(name,seed):
    rng=np.random.default_rng([610,seed])
    slow=rng.uniform([6.,7.,8.,9.],[7.,8.,9.,9.51])
    fast=rng.uniform([1.,3.,4.5],[3.,4.5,6.])
    stress=name=='estres'
    for j,x in enumerate([*fast,*slow,rng.uniform(6.,9.5)]):
        kind='pausa' if stress and j%2==1 else ('doble' if (seed+j)%4==0 else 'simple')
        yield kind,float(x),float(x),.11
    yield 'nulo',None,2.,.11
    yield 'parcial',None,float(rng.uniform(1.1,3.2)),.11
    yield 'detenido',None,float(slow[1]),(.105 if stress else .11)
    yield 'activo',None,float(rng.uniform(10.1,14.)),.11

def generate(job):
    name,seed,seal=job
    folder=ROOT/name
    rows=folder/f'{seed}.json'
    if rows.exists():
        assert json.loads(rows.read_text())['seal']==seal
        return
    with patch.dict(sim.prev.old.BANK,banco61=(folder,range(seed,seed+1))):
        sample=list(sim.series('banco61',seed))[2+seed%2]
    hand,_,spot,axis=sim.geometry(sample,0.)
    rng=np.random.default_rng([611,seed])
    cfg=dict(sample,delay54=float(rng.uniform(.10,.75)),direction=float(rng.uniform(-np.pi,np.pi)),
             tau54=2.,shape54=1.,wave=True,spot_xy=spot.tolist(),axis_xy=axis.tolist(),
             power61=float(rng.uniform(.8,1.85)))
    if name=='estres':
        cfg.update(crf=int(rng.choice([23,27])),power61=float(rng.uniform(.7,2.15)),
                   spec=True,sweep=float(rng.uniform(.18,.48)),peak=float(rng.uniform(7.4,9.65)))
    saved=[]
    for j,(kind,goal,virtual,limit) in enumerate(schedule(name,seed)):
        key=sha256(f'61/{seed}/{j}'.encode()).hexdigest()[:24]
        c=dict(cfg,key=key,law61=kind,goal=goal,virtual=virtual,limit61=limit)
        cam=sim.CameraMotion(c)
        with patch.object(sim,'fields',field):
            record=sim.render(hand,c,folder/'clips',cam)
        assert cam.n==10*c['fps']
        row=dict(seed=seed,key=key,sha=record['sha256'],kind=kind,T=goal,start=c['start'],spec=bool(c['spec']),
                 glove=bool(hand.glove),fps=c['fps'],power=c['power61'],crf=c['crf'])
        if name!='entrena':
            e,d=decide(*visit(folder/'clips'/(key+'.mp4')),'60')
            row.update(base={k:float(e[k]) for k in ('onset','at','t90')} if e else None,why=d['why'])
        saved.append(row)
    rows.write_text(json.dumps(dict(seal=seal,rows=saved)))

if __name__=='__main__':
    start=time.monotonic()
    seal=sha256(Path(__file__).read_bytes()+tag().encode()).hexdigest()
    with ProcessPoolExecutor(int(os.getenv('NCPU','14')),initializer=pool_init) as p:
        for name in sys.argv[1:]:
            (ROOT/name/'clips').mkdir(parents=True,exist_ok=True)
            a,n=SETS[name]
            for i,_ in enumerate(p.map(generate,[(name,s,seal) for s in range(a,a+n)]),1):
                if i%4==0:print(name,i,round(time.monotonic()-start,2),flush=True)
