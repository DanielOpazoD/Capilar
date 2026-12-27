"""Entrenamiento con longitudes independientes de T90. Los bancos de examen están excluidos."""
import json
import numpy as np
from campos35 import TRAIN as PREV,AXIS,read,source
from simular33 import deficit
from formar33 import truth
from observar36 import ROOT
from optica35 import encode

TRAIN=(*PREV,'luzForma','focos')


def examples(bank):
    if bank not in TRAIN:
        raise ValueError('Banco ajeno a la formación')
    keys,hashes,x=read(bank)
    rows={r['key']:r for r in map(json.loads,(source(bank)/'truth.jsonl').read_text().splitlines())}
    batch=[rows[k] for k in keys]
    if not all(r.get('sha256',r.get('hash'))==h for r,h in zip(batch,hashes,strict=True)):
        raise ValueError('Serie de formación alterada')
    if bank in ('forma30','curso','aprende'):
        t,d=truth(bank,batch,np.broadcast_to(AXIS,(len(x),len(AXIS))))
    else:
        t=np.array([r['T'] or 0. for r in batch],'f')
        d=np.stack([deficit(AXIS,r) for r in batch]).astype('f')
    return keys,x,t,d


def view(x,end):
    # El cero del tiempo es siempre el comienzo de la retirada.
    a=x.copy()
    a[:,:,-1]*=AXIS[None,:]<=np.asarray(end).reshape(-1,1)
    z=encode(a)
    mask=a[:,:,-1].copy()
    return z,mask


def build(bank):
    target=ROOT/'alumnos'/(bank+'.npz')
    if target.exists():
        return
    keys,x,t,d=examples(bank)
    rng=np.random.default_rng(36010+TRAIN.index(bank))
    # Cuatro instantes aleatorios por película, sin observar las etiquetas.
    windows=[(2.85,5.65),(5.65,8.65),(8.65,12.65),(12.65,21.45)]
    ends=np.array([rng.uniform(a,b,len(x)) for a,b in windows],'f')
    zs=[];ms=[]
    for j in range(0,len(x),40):
        subset=x[j:j+40]
        z,m=view(np.tile(subset,(len(windows),1,1)),ends[:,j:j+40].reshape(-1))
        zs.append(z.reshape(len(windows),len(subset),*z.shape[1:]).astype('f2'))
        ms.append(m.reshape(len(windows),len(subset),-1))
    z=np.concatenate(zs,1)
    m=np.concatenate(ms,1)
    assert np.isfinite(z).all() and np.all(m.sum(-1)>=9)
    with target.with_suffix('.part').open('wb') as f:
        np.savez(f,z=z,m=m,t=t,d=d,keys=keys)
    target.with_suffix('.part').replace(target)
    print(bank,len(t),int((t>0).sum()),int(((m*AXIS).max(-1)<t).sum()),flush=True)


if __name__=='__main__':
    (ROOT/'alumnos').mkdir(exist_ok=True,parents=True)
    for name in TRAIN:
        build(name)
