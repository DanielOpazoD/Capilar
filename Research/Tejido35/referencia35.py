"""Referencia de 34 con rescate por señal. Sin contorno. No se mira el manifiesto."""
from concurrent.futures import ProcessPoolExecutor
import os
import sys
import numpy as np
import torch
from simular35 import ROOT
from referencia34 import fixed,baseline,predictions,check_rest
from retirada34 import confirm
from rejilla34 import one
from red34 import infer,ARMS
from decidir34 import load,predict
from confianza34 import optical


def check(job):
    path,trace,needs,added,onset=job
    rest=bool(needs and check_rest((path,trace)))
    return rest,bool(rest and not added and confirm(path,onset)['ok'])


def build(bank):
    with np.load(ROOT/'series'/(bank+'.npz')) as f:
        valid=f['reasons']==''
        keys=f['keys'][valid]
        hashes=f['hashes'][valid]
        q=fixed(baseline(f['x']),f['info'],predictions(f['raw']))
    possible=q['add']|(~q['keep']&(q['strength']>1.)&(q['score']> -5.))
    files=[ROOT/'trazas'/bank/(k+'.npz') for k in keys]
    jobs=[(ROOT/bank/'clips'/(k+'.mp4'),file,needs,added,float(onset))
          for k,file,needs,added,onset in zip(keys,files,possible,q['add'],q['info'][:,0],strict=True)]
    with ProcessPoolExecutor(int(os.getenv('NCPU','3'))) as pool:
        g=np.stack(list(pool.map(one,zip(files,hashes,strict=True),chunksize=16)))
        future=pool.map(check,jobs,chunksize=5)
        q['optics']=np.concatenate([optical(a) for a in np.array_split(g,(len(g)+99)//100)])
        x=np.stack([infer(g,k) for k in ARMS],1)
        robust=infer(g,'estable')[:,:,0].mean(1)
        q['rest'],q['timing']=np.asarray(list(future)).T
    q['admit']=q['keep']|(q['add']&q['rest'])
    old=predict(q,x,load())
    folder=ROOT/'base'
    folder.mkdir(exist_ok=True)
    with (folder/(bank+'.part')).open('wb') as f:
        np.savez(f,keys=keys,hashes=hashes,base=old['value'],stable=robust,admit=old['admit'],
                 radius=old['radius'],onset=q['info'][:,0])
    (folder/(bank+'.part')).replace(folder/(bank+'.npz'))
    print(bank,'referencia lista',flush=True)


if __name__=='__main__':
    torch.set_num_threads(2)
    for name in sys.argv[1:]:
        build(name)
