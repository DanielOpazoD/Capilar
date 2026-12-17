"""Pronóstico condicional y reloj de quiebre. No conocen el color de reposo."""
from pathlib import Path
from functools import lru_cache
from hashlib import sha256
import numpy as np
from banco46 import ROOT

FILE = ROOT/'ondas.npz'

@lru_cache(None)
def model():
    expected = Path(__file__).with_name('modelos.sha256').read_text().splitlines()[1].split()[0]
    if sha256(FILE.read_bytes()).hexdigest()!=expected:
        raise ValueError('Pesos de pronóstico diferentes a los sellados.')
    with np.load(FILE,allow_pickle=False) as f:
        return dict(f)

def apply(x,w):
    # Inferencia numérica independiente del tamaño del lote.
    z = ((x-w['mu'])/w['sd']).clip(-4.,4.)[None]
    for i in (0,1,2):
        z = np.einsum('bni,boi->bno',z,w['w'+str(i)],optimize=False)+w['b'+str(i)][:,None]
        if i<2:
            z = z/(1.+np.exp(-z.clip(-40.,40.)))
    return z

def estimate(x,w):
    age = x[:,15]
    z = apply(x,w)
    dt = age[None,:]*(1.-np.exp(z[:,:,0].clip(-3.,3.)*.31))
    ratio = np.median(dt,0)
    # Dispersión de red y residuo absoluto aprendido, no asumir calibración clínica.
    scale = .5+np.median(np.exp(z[:,:,1].clip(-2,1.5)),0)*age*.09+dt.std(0)
    residual = np.median(z[:,:,2],0)*.04+.10
    crossed,resumed = np.mean(1./(1.+np.exp(-z[:,:,3:5].clip(-30,30))),0).T
    return np.column_stack([ratio,scale,residual,crossed,resumed,age*x[:,2],age-ratio])

def infer(paths):
    if not paths:
        return {}
    vals = estimate(np.stack(list(paths.values())),model())
    return {k:v.tolist() for k,v in zip(paths,vals,strict=True)}
