"""Obtiene lecturas temporales por archivo. Sin cámaras, etiquetas ni escenas."""
from pathlib import Path
import sys
import numpy as np
import torch
from red26 import TIMES,load,sample,integrate
from aprender29 import LINEAR,path
from banco29 import SETS
from doble29 import shrink,AXIS
from evaluar26 import read

READERS={'base':('base','x',2701),'par':('pares','x',2701),'color':('pares','prior',2701),
         'yema':('pares','plain',2702),'masa':('masa','x',2701),'rgb':('masa','prior',2701),
         'doble':('doble','x',29391)}
SPEEDS=(1.,.86,1.12)
FIELDS=('mean','median','width','deficit')


def filename(g,k):
    kind,view,seed=READERS[k]
    return g/f'{kind}-{view}-{seed}.pt'


def quantile(cumulative,axis,level):
    """Invertir una distribución discreta con interpolación dentro de cada celda."""
    j=(cumulative<level).sum(1).clamp(0,len(axis)-1)
    rows=torch.arange(len(j))
    start=torch.where(j==0,0.,cumulative[rows,(j-1).clamp_min(0)])
    dx=(axis[(j+1).clamp_max(len(axis)-1)]-axis[(j-1).clamp_min(0)])*.5
    blend=((level-start)/(cumulative[rows,j]-start).clamp_min(1.e-7)).clamp(0.,1.)
    return axis[j]+dx*(blend-.5)


def crossing(remaining,axis,level):
    # Conservar un reloj único incluso con ligeras oscilaciones de la red.
    # Regla de la media móvil local para no decidir por un fotograma.
    smooth=torch.nn.functional.avg_pool1d(remaining[:,None,:],3,stride=1,padding=1,count_include_pad=False)[:,0]
    idx=(smooth<level).int()
    first=idx.argmax(1)
    j=torch.where(idx.any(1),first,len(axis)-1)
    i=(j-1).clamp_min(0)
    rows=torch.arange(len(j))
    z=smooth[rows,i]
    alpha=((z-level)/(z-smooth[rows,j]).clamp_min(1.e-6)).clamp(0.,1.)
    return torch.where(idx.any(1),axis[i]+alpha*(axis[j]-axis[i]),axis[-1])


@torch.inference_mode()
def estimate(net,data,kind):
    linear=kind=="masa"
    model,norm=net
    axis=torch.tensor(AXIS if kind=='doble' else LINEAR if linear else TIMES)
    x=torch.as_tensor(data,dtype=torch.float32)
    results=[]
    for factor in SPEEDS:
        if kind=='doble':
            v=shrink(x if factor==1. else sample(x,torch.arange(201)/16.,torch.full((len(x),),factor)))
        else:
            v=sample(x,axis,torch.full((len(x),),factor))
        logits=model((v/norm).clamp(-5.,5.))
        if linear:
            prob=torch.softmax(logits[:,:,0],dim=1)
            expected=prob@axis
            cumulative=prob.cumsum(1)
            median=quantile(cumulative,axis,.5)
            width=quantile(cumulative,axis,.85)-quantile(cumulative,axis,.15)
        else:
            level=logits[:,:,0].sigmoid()
            expected=integrate(logits,axis)
            median=crossing(level,axis,.5)
            width=(crossing(level,axis,.15)-crossing(level,axis,.85)).clamp_min(0.)
        recovery=crossing(logits[:,:,1].sigmoid(),axis,.10)
        results.append(torch.stack([expected,median,width,recovery],dim=1)/factor)
    return torch.stack(results,dim=1).numpy().astype(float)


def batch(g,s,k):
    kind,view,_=READERS[k]
    model=load(filename(g,k))
    _,n,m=SETS[s]
    pred=read(g/s/'pred28D.jsonl',n*m)
    with np.load(path(g,s,view)) as f:
        keys=f['keys']
        hashes=f['hashes']
        if any(pred[name]['hash']!=d for name,d in zip(keys,hashes,strict=True)):
            raise ValueError('Se mezclaron grabaciones')
        idx=np.array([j for j,name in enumerate(keys) if 'clean' in pred[name]])
        x=f['plain' if view=='plain' else 'x'][idx]
    if not len(x) or len(x)!=sum('clean' in p for p in pred.values()):
        raise ValueError('Faltan lecturas de referencia')
    v=np.concatenate([estimate(model,x[i:i+192],kind) for i in range(0,len(x),192)])
    if not np.isfinite(v).all() or v.shape!=(len(idx),len(SPEEDS),len(FIELDS)):
        raise ValueError('Salida incompleta')
    with (g/s/f'tiempo-{k}.npz').open('xb') as f:
        np.savez(f,keys=keys[idx],hashes=hashes[idx],values=v)
    print(s,k,len(x),flush=True)


def evidence(g,s,names):
    _,n,m=SETS[s]
    pred=read(g/s/'pred28D.jsonl',n*m)
    values={k:{} for k,p in pred.items() if 'clean' in p}
    for k in names:
        with np.load(g/s/f'tiempo-{k}.npz') as f:
            if len(f['keys'])!=len(values) or set(f['keys'])!=set(values):
                raise ValueError('Admisiones distintas')
            for key,d,a in zip(f['keys'],f['hashes'],f['values'],strict=True):
                if pred[key]['hash']!=d:
                    raise ValueError('Identidad de video')
                values[key][k]=a
    with np.load(g/s/'cola.npz') as f:
        keys=f['keys'].tolist()
        if len(keys)!=len(set(keys)) or set(values)-set(keys):
            raise ValueError('Falta el ajuste de la cola')
        for key,d,v in zip(keys,f['hashes'],f['values'],strict=True):
            if pred[key]['hash']!=d:
                raise ValueError('Identidad de la cola')
            if key in values:
                values[key]['curvas']=v
    return pred,values


if __name__=='__main__':
    from inverso29 import register
    register()
    torch.set_num_threads(2)
    for k in sys.argv[3:] or READERS:
        batch(Path(sys.argv[1]),sys.argv[2],k)
