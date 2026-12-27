"""Veto adicional para el segundo estudio. El reposo no cambia el valor del tiempo estimado."""
from hashlib import sha256
from pathlib import Path
import numpy as np
from inferir62 import HERE,signature,check,guard

def delta(z):
    def read(x):
        def opponent(v):
            color=v.mean((-2,-3))
            return 100.*np.log((color[...,1]+8.)/(color[...,2]+8.))
        return opponent(x[...,3:11,3:9,:])-opponent(x[...,17:23,2:10,:])
    s=read(z['x'])
    b=read(z['rest'])
    initial=np.median(s[:,1:7],1)
    last=np.median(s[:,-6:],1)
    return (last-b)/np.maximum(.01,initial-last)

def vet(z):
    g=guard(z)
    diff=delta(z)
    # Bandera de contradicción. Queda margen frente al 10 % residual y se vetan cambios en ambos sentidos.
    g['ok'] &= np.isfinite(diff)&(abs(diff)<=.075)
    return g

def lock2():
    h=sha256(signature().encode())
    for f in ['Adenda.md','contraste62.py','negativos62.py','reposo62.py','confirmar62.py','lector62.py']:
        h.update(f.encode()+b'\0'+sha256((HERE/f).read_bytes()).digest())
    return h.hexdigest()

def check2():
    check()
    if (HERE/'segundo.sha256').read_text().strip()!=lock2():raise ValueError('Cambió el segundo protocolo.')
