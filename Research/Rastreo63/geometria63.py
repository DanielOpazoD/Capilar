"""El evaluador es la única capa posterior al entrenamiento que recibe la verdad espacial."""
import numpy as np
from evidencia63 import core

def geometry(z,raw,previous=None):
    f=z['flow']
    cover=core(f[...,2])>.5
    unit=z['unit'].astype('f')[:,None,None]
    e0=core(np.linalg.norm(f[...,:2],axis=-1))*unit
    e1=core(np.linalg.norm(f[...,:2]-raw['flow'],axis=-1))*unit
    info=dict(mask=cover,light=core(f[...,3]),shine=core(raw['spec']),valid=core(raw['valid']),
              fixed=e0,tracking=e1,truth=z['aux'][...,1:],pose=raw['r'].mean(0))
    if previous is not None:info['pose62']=previous['r'].mean(0)
    return info

def corr(a,b):
    if len(a)<2 or min(a.std(),b.std())<1.e-8:return None
    return float(np.corrcoef(a,b)[0,1])

def stats(g):
    m=g['mask']
    def errors(x):
        if x.size==0:return None
        return dict(n=int(x.size),median=float(np.median(x)),mean=float(np.mean(x)),p90=float(np.quantile(x,.9)),
                    within=float((x<=1.).mean()))
    def angles(y):
        a=[]
        for i in (0,1):
            t=g['truth'][...,i]
            v=y[...,i]
            good=abs(t)>np.deg2rad(2.)
            a.append(dict(correlation=corr(t.flatten(),v.flatten()),
                mae=float(np.rad2deg(abs(t-v)).mean()),
                sign=float((t[good]*v[good]>0.).mean()) if np.any(good) else None,
                n=int(good.sum())))
        return a
    intense=g['light']>=.1
    high=g['shine']>=.1
    acceptable=g['valid']>=.61
    def rate(a,b):return float(a[b].mean()) if b.any() else None
    def compare(mask):
        return dict(globalOnly=errors(g['fixed'][mask]),local=errors(g['tracking'][mask]))
    return dict(all=compare(m),shine=compare(intense&m),matte=compare(~intense&m),
          moving=compare(m&(g['fixed']>=1.)),still=compare(m&(g['fixed']<1.)),
          lightCorr=corr(g['light'][m],g['shine'][m]),lightRecall=rate(high,m&intense),lightPrecision=rate(intense,high&m),
          validRecall=rate(acceptable,m),validPrecision=rate(m,acceptable),
          pose=angles(g['pose']),pose62=angles(g['pose62']) if 'pose62' in g else None)

def concatenate(items):
    return {k:np.concatenate([x[k] for x in items]) for k in items[0]}

def improvement_by_hand(g,seeds):
    # Comparar errores con el mismo peso por mano, sin fingir independencia entre celdas.
    deltas=[]
    for seed in sorted(set(seeds)):
        idx=seeds==seed
        m=g['mask'][idx]
        if m.any():deltas.append(float((g['fixed'][idx][m]-g['tracking'][idx][m]).mean()))
    draws=np.random.default_rng(6382).choice(deltas,(5000,len(deltas))).mean(1)
    return dict(n=len(deltas),better=int((np.array(deltas)>0).sum()),gain=float(np.mean(deltas)),
                limits=np.quantile(draws,[.025,.975]).tolist())
