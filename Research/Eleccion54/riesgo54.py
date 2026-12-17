"""Dos estimaciones de la ventaja sobre la misma propuesta de referencia."""
from functools import lru_cache
from hashlib import sha256
import numpy as np
from banco54 import HERE,ROOT
from rasgos54 import candidates,BASE,N
from reloj49 import forest

def paired(d,ii):
    # Las once estimaciones comparten el mismo registro. El ajuste en el tiempo propuesto
    # por cada reloj se representa también respecto de cuatro competidores fijos.
    x = d['local'][ii]
    a = x[:,[0,1,3,9,BASE]]
    return np.c_[d['x'][ii],a[:,:,19:48:3].reshape(len(ii),-1)].astype('f')

def probability(x):
    v = np.exp(x-x.max(1,keepdims=True))
    return v/v.sum(1,keepdims=True)

def infer(d,ii,p):
    n = len(ii)
    left = forest(paired(d,ii),p,'a').mean(1)
    right = forest(candidates(d,ii),p,'b').mean(1).reshape(n,N,-1)
    t = d['times'][ii]
    dt = abs(t-t[:,BASE:])
    def pool(z):
        delta = z[:,:,0]*(.30+dt)
        merit = .72*delta+.28*z[:,:,1]
        value = merit+.42*z[:,:,2]
        return value-value[:,BASE:]
    panel = pool(left[:,:3*N].reshape(n,N,3))
    share = pool(right)
    return dict(panel=panel,local=share,correct=left[:,3*N:4*N],under=left[:,-1])

@lru_cache(None)
def load_weights(manifest):
    h,k = (HERE/manifest).read_text().split()
    path = ROOT/k
    if sha256(path.read_bytes()).hexdigest()!=h:
        raise ValueError('Pesos de elección incorrectos')
    with np.load(path,allow_pickle=False) as f:
        return dict(f)
