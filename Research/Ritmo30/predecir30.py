"""Inferencia por archivo sin etiquetas, preselección de cámara ni versión anterior."""
from functools import lru_cache
import numpy as np
import joblib
from scipy.special import logit
from red30 import KINDS,predict
from datos30 import load
import perfil30


@lru_cache(maxsize=2)
def forest(path):
    return joblib.load(path)


def need_profile(params):
    # Sólo el bosque, las plantillas y el verificador espacial necesitan
    # la rama de 128 MB. Una combinación sin esos pesos la omite por completo.
    return params['detector'] in (2,3,4,6,7) or any(params['weights'][4*len(KINDS):-1])


def estimates(b,x,prof=None):
    # Cada fila es un video. No mezclar información entre archivos.
    r=np.stack([predict(b/(k+'.pt'),x) for k in KINDS],axis=1)
    means=r[:,:,0]
    t=r[:,:,:4].reshape(len(x),-1)
    logits=r[:,:,5]
    combined=logits.mean(1)
    low=np.quantile(logits,.25,axis=1)
    if prof is None:
        p=phys=f=np.zeros(len(x))
        profile_times=np.zeros((len(x),3))
    else:
        cls,reg=forest(b/'perfil30.joblib')
        p=logit(cls.predict_proba(prof)[:,1].clip(.003,.997))
        phys=reg.predict(prof)
        # Comparación directa con el testigo negativo en la tercera fila.
        f=np.log1p(prof[:,1])-np.log1p(prof[:,28])
        profile_times=prof[:,[0,9,18]]
    scores=np.column_stack([combined,low,combined+.30*p,low+.30*p,
                            combined+.18*p+.32*f,logits[:,-1],p,f])
    times=np.column_stack([t,phys,profile_times])
    widths=.26+.30*r[:,:,4].mean(1)+.50*means.std(1)+.14*abs(means.mean(1)-r[:,:,2].mean(1))
    if not all(np.isfinite(v).all() for v in (scores,times,widths)):
        raise ValueError('Predicción no finita')
    return times,scores,widths


def inputs(b,s,params=None):
    keys,hashes,x=load(b,s)
    if params is not None and not need_profile(params):
        return keys,hashes,*estimates(b,x)
    with np.load(b/'perfiles'/(s+'.npz')) as f:
        if f['keys'].tolist()!=keys or f['hashes'].tolist()!=hashes:
            raise ValueError('Perfiles no emparejados')
        features=f['x']
    return keys,hashes,*estimates(b,x,features)


def point(times,weights):
    return np.maximum(.05,times@np.asarray(weights[:-1])+weights[-1])


def apply(times,scores,scale,params):
    t=point(times,params['weights'])
    s=scores[:,params['detector']]
    radius=scale*params['factor']
    if not np.isfinite(radius).all() or not np.isfinite(t).all():
        raise ValueError('Incertidumbre o estimación no finita')
    return [dict(candidate=float(v),score=float(q),
                 main=float(v) if q>params['cut'] else None,
                 relaxed=float(v) if q>params['relaxed'] else None,
                 interval=[max(0.,float(v-r)),float(v+r)] if q>params['cut'] else None)
            for v,q,r in zip(t,s,radius,strict=True)]


def single(b,x,obs,params):
    prof=perfil30.features(obs)[None] if need_profile(params) else None
    return apply(*estimates(b,x[None],prof),params)[0]
