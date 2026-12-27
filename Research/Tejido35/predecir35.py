"""Inferencia del reloj en datos registrados, previa a cualquier enlace con etiquetas."""
from hashlib import sha256
import sys
import numpy as np
import torch
from campos35 import ROOT,AXIS,read
from optica35 import encode
from red35 import BRANCHES,SEEDS,infer


def fingerprint(name):
    return sha256(b''.join((ROOT/'pesos'/f'{name}-{s}.pt').read_bytes() for s in SEEDS)).hexdigest()


def observed(x,end=21.3):
    z,diag=encode(x,'tejido',end=end,diagnostics=True)
    m=diag['seen']
    t=AXIS[None,:]
    early=m*(t>=.50)*(t<=1.65)
    body=m*(t>=.50)*(t<=10.)
    late=m*(t>=7.)*(t<=13.5)
    def mean(k,mask):
        return (diag[k]*mask).sum(1)/mask.sum(1).clip(1.)
    stats=np.column_stack([mean('glare',early),mean('glare',body),
                           mean('support',early),mean('support',body),
                           mean('residual',body),mean('color',early),
                           mean('tissue',early),mean('tissue',late),
                           (m*t).max(1)])
    return z,diag,stats


def score(x,branches=BRANCHES,end=21.3):
    z,d,stats=observed(x,end)
    values={}
    if 'color' in branches:
        values['color']=infer(encode(x,'color',end),d['seen'],'color')
    for b in branches:
        if b!='color':
            values[b]=infer(z,d['seen'],b)
    return values,stats


def predict(bank,name):
    dst=ROOT/'pred'
    dst.mkdir(exist_ok=True)
    mode=BRANCHES[name]
    with np.load(ROOT/'optica'/(bank+'-'+mode+'.npz')) as f:
        keys,hashes,z,mask=(f[k] for k in ('keys','hashes','z','mask'))
    results=infer(z,mask,name)
    file=dst/(bank+'-'+name+'.npz')
    with file.with_suffix('.part').open('wb') as f:
        np.savez(f,keys=keys,hashes=hashes,output=results,weights=fingerprint(name))
    file.with_suffix('.part').replace(file)
    print(bank,name,'listo',flush=True)


def optics(bank):
    keys,hashes,x=read(bank)
    stats=np.concatenate([observed(a)[2] for a in np.array_split(x,(len(x)+47)//48)])
    (ROOT/'pred').mkdir(exist_ok=True)
    file=ROOT/'pred'/(bank+'-luz.npz')
    with file.with_suffix('.part').open('wb') as f:
        np.savez(f,keys=keys,hashes=hashes,output=stats)
    file.with_suffix('.part').replace(file)


def predictions(bank,keys,hashes):
    result={}
    for b in [*BRANCHES,'luz']:
        with np.load(ROOT/'pred'/(bank+'-'+b+'.npz')) as f:
            if b!='luz' and str(f['weights'])!=fingerprint(b):
                raise ValueError('Los pesos han cambiado')
            if not np.array_equal(keys,f['keys']) or not np.array_equal(hashes,f['hashes']):
                raise ValueError('Identificadores desalineados')
            result[b]=f['output']
    return result


if __name__=='__main__':
    torch.set_num_threads(2)
    for bank in sys.argv[1:]:
        optics(bank)
        for b in BRANCHES:
            predict(bank,b)
