"""Política por archivo. Admite como máximo las claves que ya admitía 34."""
from functools import lru_cache
import json
import numpy as np
from campos35 import ROOT
from predecir35 import fingerprint
from red35 import BRANCHES

CLOCKS=('base','stable',*BRANCHES)


@lru_cache(1)
def load():
    p=json.loads((ROOT/'politica.json').read_text())
    if p['models']!={b:fingerprint(b) for b in BRANCHES} or p['clocks']!=list(CLOCKS):
        raise ValueError('Medición no reproducible con los pesos instalados')
    return p


def signals(q):
    net=np.stack([q[b] for b in BRANCHES],1)
    y=np.column_stack((q['base'],q['stable'],net[:,:,:,0].mean(2)))
    # Las dos ramas ópticas aprenden presencia de tejido con controles de luz.
    # Acotar cuánto puede aportar la amplitud temprana al segundo testigo.
    a=q['luz']
    light=(a[:,0]>.028)|(a[:,1]>.025)
    proof=net[:,1:,:,1].mean((1,2))+.8*np.clip((a[:,6]-.09)/.09,-1.,1.)
    sd=net[:,:,:,0].std((1,2))
    spread=.15+.42*sd+.32*y.std(1)+.27*net[:,:,:,2:].std(3).mean((1,2))+.12*q['radius']
    return y,light,proof,spread


def design(y):
    # Transición por la mediana de los relojes observables, no por el T90 real.
    w=np.clip((np.median(y,axis=1)-4.)/3.4,0.,1.)
    a=np.column_stack([1.-w,w])
    return a[:,:,None]*y[:,None,:],a


def blend(y,p):
    a,b=design(y)
    return (a*np.asarray(p['coef'])[None]).sum((1,2))+b@np.asarray(p['offset'])


def predict(q,p):
    y,light,proof,spread=signals(q)
    value=blend(y,p)
    if not np.isfinite(value).all() or np.any(value<=0):
        raise ValueError('Cifra inválida')
    support=(value<=q['luz'][:,8])
    glare=light&(proof<p['floor'])
    ok=q['admit']&support&~glare
    return dict(y=y,value=value,admit=ok,glare=glare,proof=proof,support=support,
                radius=spread*p.get('factor',1.))
