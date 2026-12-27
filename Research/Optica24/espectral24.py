"""Contraste ortogonal y corrección continua. Evaluación independiente."""
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
import numpy as np
from lector24 import camera,fit_curve
import lector24


def project(x,q,k=.25):
    # Firma de tejido (k,1) y brillo (1,q) en R,G. El producto con
    # (1,-k) anula el tejido. No se usa la constante temporal del reflejo.
    red,green = x[...,0],x[...,1]
    shine = np.clip((red-k*green)/(1-k*q),0,.85)
    return green-q*shine,shine


def optical(t,roi,shaft,gain):
    early = t<=t[0]+.22
    late = t>=t[-1]-1.5
    def differences(x):
        base = np.median(x[late],axis=0)**2.2
        return (x*np.exp(-gain[:,None,:]))**2.2-base,base
    control,_ = differences(shaft)
    end = np.median(control[early],axis=0)
    usable = (end[:,0]>.02)&(end[:,1]>.02)&(np.max(shaft[early,:,:2],axis=(0,2))<.976)
    # Regularización a iluminación neutra cuando los testigos carecen de brillo.
    q = 1.
    if usable.sum()>=3:
        q = np.clip(np.median(end[usable,1]/end[usable,0]),.65,1.55)
    change,rest = differences(roi)
    diffuse,specular = project(change,q)
    density = np.log1p(np.maximum(-.7,diffuse/np.maximum(rest[None,:,1],.025)))
    density -= np.median(density[late],axis=0)
    amp = np.median(density[early],axis=0)
    gloss = np.median(specular[early],axis=0)
    ok = (np.max(roi[early,:,:2],axis=(0,2))<.972)&(amp>.065)&(gloss<.14)
    out = dict(q=float(q),clean=int(ok.sum()))
    if ok.sum()<5:
        return out
    weights = np.where(ok,np.clip(amp,0,.52)/(1+gloss*32),0.)
    signal = np.average(density,axis=1,weights=weights)
    if np.std(signal[late])>.15*np.median(signal[early]):
        return out
    d,a,shape,err,success = fit_curve(t,signal,early)
    if success and err<.08 and a<2.45 and d<.74*t[-1]:
        out['orthogonal'] = d
    return out


def trial(path):
    with np.load(path) as f:
        obs = dict(f)
    row = lector24.predict((path,True))
    if 't' not in obs or row.get('vote',0)<.72:
        return row
    t = obs['t']
    g = camera(obs['shaft']/255.,obs['background']/255.,t>=t[-1]-1.5)
    row.update(optical(t,obs['aligned']/255.,obs['shaft']/255.,g))
    return row


if __name__=='__main__':
    w,split,output = Path(sys.argv[1]),sys.argv[2],Path(sys.argv[3])
    paths = sorted((w/split/'cache').glob('*.npz'))
    if not paths:
        raise ValueError('Falta el banco')
    with ProcessPoolExecutor(7,initializer=lector24.init,initargs=(w,)) as pool,output.open('x') as out:
        for r in pool.map(trial,paths,chunksize=6):
            print(json.dumps(r,allow_nan=False),file=out)
