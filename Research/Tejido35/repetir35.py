"""Transferencia descriptiva en trayectorias y admisiones congeladas de rondas anteriores."""
from concurrent.futures import ProcessPoolExecutor
import csv
import os
import sys
import numpy as np
import torch
from campos35 import ROOT,grid
from rejilla34 import storage,ROOT as E,grid as original
from red34 import infer as stable
from predecir35 import score
from decidir35 import load,predict
from laboratorio35 import save,report

BANKS=('historico','transferencia','principal','replica','anterior','lentos','finos')


def one(r):
    path=storage(r['bank'])/'trazas'/r['bank']/(r['key']+'.npz')
    with np.load(path) as f:
        if str(f['digest'])!=r['digest']:
            raise ValueError('Cambió un archivo antiguo')
        return grid(f),original(f)


def cache(name):
    folder=ROOT/'anteriores'
    folder.mkdir(exist_ok=True)
    with (E/(name+'.csv')).open(encoding='utf-8-sig') as f:
        accepted=[r for r in csv.DictReader(f) if r['total'] and r['rep']=='False']
    with ProcessPoolExecutor(int(os.getenv('NCPU','2'))) as pool:
        x,g=map(np.stack,zip(*pool.map(one,accepted,chunksize=12),strict=True))
    with (folder/(name+'.part')).open('wb') as f:
        np.savez(f,keys=[r['key'] for r in accepted],x=x,g=g)
    (folder/(name+'.part')).replace(folder/(name+'.npz'))
    print(name,'preparado',flush=True)


def repeat(name,p):
    with (E/(name+'.csv')).open(encoding='utf-8-sig') as f:
        rows=[r for r in csv.DictReader(f) if r['rep']=='False']
    accepted=[r for r in rows if r['total']]
    with np.load(ROOT/'anteriores'/(name+'.npz')) as f:
        if not np.array_equal([r['key'] for r in accepted],f['keys']):
            raise ValueError('Claves incompatibles')
        x,g=f['x'],f['g']
    for i in range(0,len(x),64):
        batch=accepted[i:i+64]
        a,stats=score(x[i:i+64])
        y=stable(g[i:i+64],'estable')[:,:,0].mean(1)
        q=dict(**a,luz=stats,base=np.array([float(r['total']) for r in batch]),stable=y,
               admit=np.ones(len(batch),bool),radius=np.zeros(len(batch)))
        d=predict(q,p)
        for j,r in enumerate(batch):
            r['stable']=float(y[j])
            r['comun35']=float(d['value'][j])
            if d['admit'][j]:
                r['final35']=r['comun35']
    methods=['referencia','base','total','stable','comun35','final35']
    test=[dict(T=float(r['T']),**{k:float(r[k]) for k in methods if r.get(k)}) for r in rows]
    d={k:report(test,k) for k in methods}
    d['lost']=[r['key'] for r in rows if not float(r['T']) and r['total'] and not r.get('final35')]
    print(name,[(k,d[k]['hits'],d[k]['read'],d[k]['fp']) for k in ('total','stable','final35')],flush=True)
    return d


if __name__=='__main__':
    torch.set_num_threads(2)
    if '--preparar' in sys.argv:
        for name in BANKS:
            cache(name)
    else:
        policy=load()
        save(ROOT/'anteriores.json',{k:repeat(k,policy) for k in BANKS})
