"""Reconstruir el lector 33 completo, incluido el rescate. Nunca usa T ni la escena simulada."""
from concurrent.futures import ProcessPoolExecutor
import os
import sys
import numpy as np
import torch

from extraer33 import HIST
from series33 import baseline,series,CHANNELS
from inferir33 import predictions,read
from decidir33 import apply,load,evidence
from reposo33 import rest
from rejilla34 import ROOT,PREV,storage,source


def fixed(base,info,pred):
    time,add,radius=apply(**base,info=info,pred=pred,policy=load())
    strength,spread,_=evidence(base['score'],pred)
    return dict(**base,clock=time,add=add,radius=radius,strength=strength,spread=spread,info=info)


def check_rest(job):
    path,trace=job
    with np.load(trace) as f:
        return rest(path,f)


def reference(bank):
    path=storage(bank)
    with np.load(path/'series'/(bank+'.npz')) as f:
        keys=f['keys'][f['reasons']=='']
        info=f['info']
        if path==PREV:
            with np.load(path/'series'/(bank+'-base.npz')) as b:
                if not np.array_equal(keys,b['keys']):
                    raise ValueError('Claves de referencia desalineadas')
                base={k:b[k] for k in ('prior','keep','score')}
            v,_=read(bank,keys)
        else:
            base=baseline(f['x'],historical=bank=='transferencia')
            v=predictions(f['raw'])
    q=fixed(base,info,v)
    before=np.zeros(len(keys),bool)
    if bank not in HIST and bank!='transferencia':
        # Comprobar también candidatos prudentes para la recuperación independiente.
        possible=q['add']|(~q['keep']&(q['strength']>1.)&(q['score']> -5.))
        jobs=[(source(bank)/'clips'/(key+'.mp4'),path/'trazas'/bank/(key+'.npz'))
              for key in keys[possible]]
        if jobs:
            with ProcessPoolExecutor(int(os.getenv('NREST','4'))) as pool:
                before[possible]=list(pool.map(check_rest,jobs,chunksize=3))
    dst=ROOT/'referencia'
    dst.mkdir(exist_ok=True)
    with (dst/(bank+'.part')).open('wb') as f:
        np.savez(f,keys=keys,rest=before,admit=q['keep']|(before&q['add']),**q)
    (dst/(bank+'.part')).replace(dst/(bank+'.npz'))
    print(bank,'procesado',flush=True)


def single(path,o):
    info=np.array([[o['onset'],len(o['t']),o['n_raw'],o['t'][-1],o['distance'],o['mass'],o['after'],o['confidence']]])
    raw=np.stack([series(o[k],o) for k in CHANNELS])[None]
    q=fixed(baseline(o['x'][None]),info,predictions(raw))
    possible=q['add']|(~q['keep']&(q['strength']>1.)&(q['score']> -5.))
    before=np.array([bool(possible[0] and rest(path,o))])
    return dict(rest=before,admit=q['keep']|(before&q['add']),**q)


if __name__=='__main__':
    torch.set_num_threads(2)
    for bank in sys.argv[1:]:
        reference(bank)
