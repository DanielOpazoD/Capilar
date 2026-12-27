"""Extensión exploratoria, solo en formación. Dilatar curvas sin inventar la cola."""
import sys
import numpy as np
import torch
from formar33 import collect,train
from series33 import ROOT
from red33 import N,ensemble
from inferir33 import signals

EXTRA=(33113,33119,33139)
NAME='conjunto'


def stretch(data,seed):
    raw,y,target=data
    rng=np.random.default_rng(seed)
    time=raw[:,0,:,-1]
    phi=rng.uniform(.90,1.32,len(time)).astype('f')
    # Cuando se acelera el fenómeno también se acorta la observación.
    # No introducir mesetas al completar una curva con su último valor.
    end=np.minimum(time[:,-1],time[:,-1]*phi)*rng.uniform(.93,1.,len(time))
    use=(end>10.)&(y*phi<end-.20)
    ids=np.flatnonzero(use)
    v=raw[ids].copy()
    axes=np.linspace(.25,end[ids],N).T.astype('f')
    xp=axes/phi[ids,None]
    origin=(xp-time[ids,:1])/(time[ids,-1:]-time[ids,:1])*(N-1)
    ix=np.floor(origin).astype('i').clip(0,N-2)
    a=(origin-ix).clip(0,1).astype('f')
    k=ids[:,None]
    corr=target[k,ix]*(1-a)+target[k,ix+1]*a
    for j in range(v.shape[1]):
        q=raw[:,j]
        v[:,j]=q[k,ix]*(1-a[:,:,None])+q[k,ix+1]*a[:,:,None]
    v[:,:,:,-1]=axes[:,None]
    v[:,:,:,-2]*=(origin>=0)[:,None,:]
    return tuple(np.concatenate([x,z]) for x,z in zip(data,(v,y[ids]*phi[ids],corr),strict=True))


def infer(bank):
    f=signals(bank)
    y=ensemble(ROOT,NAME,f['raw'],EXTRA)
    np.savez(ROOT/'pred'/f'{bank}-extra.npz',pred=y[:,0],keys=f['keys'][f['reasons']==''])
    print(bank,'extendido',flush=True)


if __name__=='__main__':
    torch.set_num_threads(2)
    if sys.argv[1]=='formar':
        data=collect()
        for seed in EXTRA:
            train(ROOT,stretch(data,seed),NAME,seed,'mps' if torch.backends.mps.is_available() else 'cpu',epochs=19)
    else:
        for bank in sys.argv[1:]:
            infer(bank)
