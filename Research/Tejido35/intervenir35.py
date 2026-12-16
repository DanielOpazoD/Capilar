"""Intervenciones sobre señal registrada, sin recortar de nuevo el seguimiento ni reentrenar."""
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
import os
import sys
import numpy as np
import torch
from auditar33 import identical
from campos35 import ROOT,read,AXIS
from laboratorio35 import manifest,pairs,save
from predecir35 import score
from datos33 import report


def verify(job):
    folder,family=job
    return all(identical(folder,family[a],family[b]) for a,b in [('a','b'),('b','c')])


def check(bank):
    groups=defaultdict(dict)
    for r in manifest(bank).values():
        groups[r['seed']][r['kind']]=r
    folder=ROOT/bank/'clips'
    with ProcessPoolExecutor(int(os.getenv('NCPU','3'))) as pool:
        result=list(pool.map(verify,[(folder,x) for x in groups.values()],chunksize=3))
    data=dict(families=len(result),identical=int(sum(result)))
    save(ROOT/('prefijos-'+bank+'.json'),data)
    if not all(result):
        raise ValueError('Prefijos distintos en un trío')
    print('Prefijos',bank,data,flush=True)


def clocks(x,end=21.3):
    values=defaultdict(list)
    for chunk in np.array_split(x,(len(x)+39)//40):
        out,_=score(chunk,end=end)
        for k,v in out.items():
            values[k].extend(v[:,:,0].mean(1))
    return {k:np.array(v) for k,v in values.items()}


def late(bank):
    truth=manifest(bank)
    keys,_,x=read(bank)
    with np.load(ROOT/'base'/(bank+'.npz')) as f:
        if not np.array_equal(keys,f['keys']):
            raise ValueError('Archivo no alineado')
        sel=f['admit']&np.array([bool(truth[k]['T']) and not truth[k]['replica'] for k in keys])
    x=x[sel]
    keys=keys[sel]
    rows=[dict(**truth[k],group=truth[k]['seed'],bank=bank) for k in keys]
    idx={k:i for i,k in enumerate(keys)}
    links=pairs(rows,'adyacentes')
    ia,ib=np.array([[idx[s['key']],idx[t['key']]] for s,t in links]).T
    delta=np.array([t['T']-s['T'] for s,t in links])
    cutoff=np.array([s['knot'] for s,t in links])
    def stats(y):
        return dict(slope=float(delta@y/(delta@delta)),order=int(sum(y>0.)),estimated=float(y.mean()))
    result=dict(n=len(links),true=float(delta.mean()),observada={},corta={},intercambio={},sustitucion={})
    for label,horizon in [('observada',21.3),('corta',14.)]:
        for k,v in clocks(x,horizon).items():
            result[label][k]=dict(**stats(v[ib]-v[ia]),
                                   slow=report([dict(T=r['T'],pred=float(t)) for r,t in zip(rows,v,strict=True)
                                                if r['T']>=6.],'pred'))
    # Sustituir las mediciones DESDE el nudo antes de estimar la luz y la
    # referencia temporal. Mantener las coordenadas y el soporte de cada video.
    a=x[ia].copy()
    b=x[ib].copy()
    after=AXIS[None,:,None]>(cutoff[:,None,None]+.12)
    u=a.copy()
    v=b.copy()
    u[:,:,:261]=np.where(after,b[:,:,:261],a[:,:,:261])
    v[:,:,:261]=np.where(after,a[:,:,:261],b[:,:,:261])
    for k,c in clocks(np.concatenate([u,v,a])).items():
        pa,pb,p0=np.split(c,3)
        result['intercambio'][k]=stats(pb-pa)
        result['sustitucion'][k]=stats(pb-p0)
    save(ROOT/('colas-'+bank+'.json'),result)
    for key in list(result)[2:]:
        print(key,{k:round(v['slope'],3) for k,v in result[key].items()},flush=True)


if __name__=='__main__':
    torch.set_num_threads(2)
    action,bank=sys.argv[1:]
    {'verificar':check,'intervenir':late}[action](bank)
