"""Matrices controladas para comprobar efectos aislados sin entrenar con ellas."""
from pathlib import Path
import sys
import json
import numpy as np
from optica27 import decompose,encode,INNER,CHECK
from perfil27 import diagnostic,profile,cross_reference,restricted
from fisica import remaining


def sample(t90=3.,shape=1.,glare=None,kind='normal',gamma=1.,gain=0.,end=15.,seed=190,noise=0.):
    t=np.arange(.2,end+.001,.08)
    u=t[:,None,None]
    rng=np.random.default_rng(seed)
    scale=np.zeros((61,1))
    scale[:25]=rng.uniform(.45,.75,(25,1))
    scale[INNER]+= .2
    y=np.array([.60,.40,.29])[None,:]*rng.uniform(.9,1.1,(61,1))
    blood=remaining(u,t90,shape) if t90 else np.zeros_like(u)
    x=y*np.exp(scale*[.05,.27,.26]*blood)
    if glare:
        z=remaining(u,glare,1.)
        amp=np.zeros((61,1))
        amp[[1,2,6,7,11,12,16,17,21,22]]=.095
        if kind!='local':
            amp[[26,27,35,36,44,45,53,54]]=.095
        if kind=='rebote':
            z=z+.45*np.exp(-((u-3.5)/.7)**2)
        x+=z*amp
    if kind=='motion':
        x*=np.exp(.05*np.cos(1.48*u)*np.exp(-.26*u)*rng.uniform(-1,1,(61,1)))
    if gain:
        x*=np.exp(gain*np.sin(1.2*u)*[.75,1.,-.8])
    x=255*np.clip(x**gamma+rng.normal(size=x.shape)*noise,0,1)
    if kind=='permuted':
        x=x[rng.permutation(len(t))]
    xy=np.zeros((len(t),2))
    if kind=='motion':
        xy[:,0]=np.cos(1.48*t)*np.exp(-.26*t)
    return dict(t=t,aligned=x[:,:25],shaft=x[:,25:],xy=xy,tip=np.array([0,0,13]))


def evaluate():
    out={}
    for name,settings in [
        ('base',{}),('gamma baja',dict(gamma=.75)),('gamma alta',dict(gamma=1.35)),
        ('ganancia',dict(gain=.11)),('rápido',dict(glare=.75)),('lento',dict(glare=9.)),
        ('misma duración',dict(glare=3.)),('rebote',dict(glare=6.,kind='rebote')),
        ('brillo local',dict(glare=6.,kind='local')),('sin sangre',dict(glare=3.,t90=None)),
        ('sin sangre local',dict(glare=5.,kind='local',t90=None)),('permutado',dict(kind='permuted'))]:
        s=decompose(sample(**settings))
        out[name]=dict(profile(s),accepted=diagnostic(s),**restricted(s))
    for k in [.8,1.25,2.]:
        obs=sample()
        obs['t']*=k
        out['escala '+str(k)]=dict(target=3*k,accepted=diagnostic(decompose(obs)))
    for end in [10.1,12.,15.]:
        errors=[]
        for shape in [.85,1.]:
            for t90 in [5.,6.,7.4]:
                val=diagnostic(decompose(sample(t90,shape,end=end)))
                errors.append(None if val is None else round(abs(val-t90),5))
        out['cola '+str(end)]=errors
    return out


if __name__=='__main__':
    out=evaluate()
    print([(k,round(v['accepted'] or 0,3) if isinstance(v,dict) else v) for k,v in out.items()])
    Path(sys.argv[1]).write_text(json.dumps(out,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
