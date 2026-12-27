"""Control mecanístico en series de log(G/R), sin entrenar ni modificar el estimador."""
from pathlib import Path
import json
import sys
import numpy as np
from sklearn.metrics import roc_auc_score
from banco29 import deficit

T=np.arange(6,233)/16
PATCHES=25
TESTS=('global','pulpejo','indistinguible')


def scores(x):
    # El contraste temprano se estima antes de que diverjan los gemelos.
    a=x[:,T<=.85].mean(1)-x[:,(T>=2.3)&(T<3.)].mean(1)
    a-=a.mean()
    late=(T>=4.)&(T<=10.)
    t=T[late]-T[late].mean()
    b=-(x[:,late]@t)/(t@t)
    return [b[:PATCHES].mean(),b[:PATCHES].mean()-b[PATCHES:].mean(),(a@b)/(a@a+1.e-12)]


def experiment(n=512):
    rng=np.random.default_rng(29479)
    rows={k:[] for k in TESTS}
    worst=0.
    for _ in range(n):
        r=dict(cfg=dict(t90=rng.uniform(6.,9.2)),curve='variable',
               fraction=rng.uniform(.35,.76),fast=rng.uniform(3.35,6.90))
        d=np.array([deficit(t,r) for t in T])
        stops=np.maximum(d,deficit(3.,r))
        amp=np.zeros((43,1))
        amp[:PATCHES,0]=rng.uniform(.012,.11)*rng.uniform(.45,1.55,PATCHES)
        noise=rng.normal(0.,.004,(43,len(T)))
        noise+=rng.normal(0.,.025,(43,1))+rng.normal(0.,.008,(43,1))*np.sin(T*rng.uniform(.15,1.4))
        noise+=rng.normal(0.,.025)*np.exp(-T/rng.uniform(.5,6.))
        real=noise+amp*d
        common=np.full_like(amp,amp[:PATCHES].mean())
        local=common.copy()
        local[PATCHES:]=0.
        for name,pattern in zip(TESTS,(common,local,amp),strict=True):
            # Después de tres segundos la absorción se congela y la luz
            # sustituye exactamente el cambio medio restante del pulpejo.
            fake=noise+amp*stops+pattern*(d-stops)
            delta=np.abs(fake[:PATCHES].mean(0)-real[:PATCHES].mean(0)).max()
            worst=max(worst,float(delta))
            rows[name].append([scores(real),scores(fake)])
    if worst>1.e-12:
        raise ValueError('Gemelos con promedios distintos')
    out=dict(pairsPerCondition=n,maxMeanDifference=worst)
    for name,s in rows.items():
        v=np.round(np.array(s).reshape(-1,3),10)
        labels=np.tile([1,0],n)
        out[name]={k:round(float(roc_auc_score(labels,y)),5)
                   for k,y in zip(['mean','tipMinusShaft','alpha'],v.T,strict=True)}
        if out[name]['mean']!=.50 or (name=='indistinguible' and set(out[name].values())!={.50}):
            raise ValueError('Información espuria en el control negativo')
    return out


if __name__=='__main__':
    result=experiment()
    print(result)
    (Path(sys.argv[1])/'Gemelos.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
