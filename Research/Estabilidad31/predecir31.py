"""Predicción de un archivo o lote. Ninguna función usa etiquetas ni otra escena."""
from functools import lru_cache
from pathlib import Path
import json
import numpy as np
from predecir30 import estimates,apply,need_profile
from reloj31 import KINDS,encoded,read_clock


@lru_cache(maxsize=4)
def parameters(folder,round_id):
    return json.loads((folder/f'modelo{round_id}.json').read_text())


def previous(b,x):
    policy=parameters(b,30)
    if need_profile(policy):
        raise ValueError('Se requiere el lector congelado de 30')
    times,score,scale=estimates(b,x)
    result=apply(times,score,scale,policy)
    old=np.array([p['candidate'] for p in result])
    gate=np.array([p['main'] is not None for p in result])
    return dict(old=old,gate=gate,rad30=scale*policy['factor'])


def capture(b,d,x,all_models=True):
    p=previous(b,x)
    if not all_models:
        keep=p['gate']
        x=x[keep]
        if not len(x):
            return p
    z=encoded(x)
    for k in KINDS:
        if not all_models and k=='testigo':
            continue
        q=read_clock(d/(k+'.pt'),z)
        if not all_models:
            tmp=np.zeros((len(keep),5))
            tmp[keep]=q
            q=tmp
        p[k]=q
    return p


def time_point(q,method):
    mean,area,median,focus,_=q.T
    if method=='esperanza':
        return .70*mean+.30*area
    if method=='mediana':
        return median
    if method=='concentracion':
        return .5*(median+focus)
    raise ValueError('Regla desconocida')


def combine(p,choice):
    a,c=p['pareado'],p['escala']
    ta=time_point(a,choice['method'])
    tc=time_point(c,choice['method'])
    w=choice['new']
    estimate=(1.-w)*p['old']+w*.5*(ta+tc)
    dispersion=np.std(np.stack([ta,tc,p['old']]),axis=0)
    scale=.22+.24*p['rad30']+.12*(a[:,4]+c[:,4])+.50*dispersion
    if not np.isfinite(estimate).all() or not np.isfinite(scale).all() or not (scale>0).all():
        raise ValueError('Tiempo o escala inválidos')
    return estimate,scale


def outputs(p,policy):
    if not p['gate'].any():
        return [None]*len(p['gate'])
    t,scale=combine(p,policy)
    radius=scale*policy['factor']
    return [dict(t90_s=float(value),intervalo_s=[max(0.,float(value-r)),float(value+r)],
                 referencia30_s=float(old)) if admitted else None
            for value,r,old,admitted in zip(t,radius,p['old'],p['gate'],strict=True)]


def single(b,d,x):
    return outputs(capture(b,d,x[None],False),parameters(d,31))[0]
