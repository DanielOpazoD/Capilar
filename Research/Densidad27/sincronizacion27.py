"""Sensibilidad del estimador a la sincronía de los 18 parches. Prueba posterior."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json
import sys
import numpy as np
from scipy.interpolate import interp1d
from optica27 import FIT,decompose,encode
from evaluar26 import read,performance,group_by_scene,error,q
from testigo27 import CONFIG,SPLIT
from veto27 import SETS


def change(obs,rate):
    # Desplazar sólo el interior de la trayectoria temporal del testigo.
    # Los anclajes inicial y final, la duración y la orientación permanecen iguales.
    if not np.isfinite(rate) or rate<=0:
        raise ValueError('Velocidad incorrecta')
    t=obs['t']
    start=max(t[0],.36)
    end=t[-1]-1.4
    axis=t.copy()
    use=(t>start)&(t<end)
    u=(t[use]-start)/(end-start)
    axis[use]=start+(end-start)*rate*u/(1.+(rate-1.)*u)
    shaft=obs['shaft'].copy()
    shaft[np.ix_(use,FIT)]=interp1d(t,shaft[:,FIT],axis=0)(axis[use])
    return dict(obs,shaft=shaft)


def sample(path):
    with np.load(path) as f:
        o=dict(f)
    data=[encode(decompose(a)) for a in (o,change(o,.5),change(o,2.))]
    return path.stem,str(o['digest']),np.stack(data)


def compare(z,s,network,weight):
    from entrenar27 import predict
    _,n,m=CONFIG if s==SPLIT else SETS[s]
    folder=z/s
    bank=read(folder/'truth.jsonl',n*m)
    preds=read(folder/'pred27.jsonl',n*m)
    for k,r in bank.items():
        r['p']=preds[k]
    paths=[folder/'cache'/(k+'.npz') for k,r in bank.items() if 'combined' in r['p']]
    with ProcessPoolExecutor(5) as pool:
        keys,hashes,data=zip(*pool.map(sample,paths,chunksize=5))
    times=predict(network,np.concatenate(data))[0].mean(axis=0).reshape(-1,3)
    for k,h,(base,slow,fast) in zip(keys,hashes,times,strict=True):
        r=bank[k]
        p=r['p']
        if r['hash']!=p['hash'] or h!=r['hash'] or not np.isclose(base,p['x'],atol=.0001,rtol=0.):
            raise ValueError('No se recuperó la rama original')
        for name,t in [('slow',slow),('fast',fast)]:
            p[name]=max(.05,p['combined']+weight*(float(t)-float(base)))
    rows=list(bank.values())
    groups=group_by_scene(rows)
    weights=np.random.default_rng(27382).multinomial(n,np.full(n,1/n),10000)
    def table(name,ref):
        values=np.zeros((n,2))
        changes=[]
        for i,g in enumerate(groups):
            for r in g.values():
                if not r['control'] and 'combined' in r['p']:
                    changes.append(abs(r['p'][name]-r['p'][ref]))
                    values[i]+=[1.,error(r,name)-error(r,ref)]
        terms=weights@values
        return dict(performance(rows,name),comparison=ref,medianChange=q(changes),p90Change=q(changes,.9),
                    deltaCI=np.quantile(terms[:,1]/terms[:,0],[.025,.975]).round(5).tolist())
    return {k:table(k,'plain' if k in ('plain','x') else 'combined')
            for k in ['plain','x','combined','slow','fast']}


def run(z,out):
    from entrenar27 import models
    import torch
    torch.set_num_threads(3)
    w=json.loads((z/'mezcla.json').read_text())['mix']['combined'][-1]
    network=models(z,'x')
    data={}
    for split in ['examen','interferencia','reto',SPLIT]:
        d=compare(z,split,network,w)
        data[split]=d
        print(split,[(k,v['hits'],v['mae'],v['deltaCI']) for k,v in d.items()],flush=True)
    (out/'Sincronia.json').write_text(json.dumps(data,allow_nan=False,indent=2)+'\n')


if __name__=='__main__':
    run(*map(Path,sys.argv[1:3]))
