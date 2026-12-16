"""Ajuste con nivel final libre y control negativo espacial en la falange."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np
import joblib
from sklearn.ensemble import ExtraTreesClassifier,ExtraTreesRegressor
from senal30 import TRAIN,length,origin,usable
from evaluar26 import read

T=np.arange(.40,12.91,.20)
DURATIONS=np.arange(.65,10.81,.20)
SUPPORT=np.arange(18,27)


def library():
    u=T[:,None]/DURATIONS[None]
    curves=[10.**(-u**k) for k in (.70,.85,1.,1.2,1.45,1.70,2.)]
    for a,k in [(.4,4.),(.67,5.),(.75,6.)]:
        h=-np.log((.1-a*np.exp(-k))/(1.-a))
        curves.append(a*np.exp(-k*u)+(1.-a)*np.exp(-h*u))
    return np.column_stack(curves)


BANK=library()


def fit(y,q):
    # Todas las curvas y observaciones se proyectan sobre el mismo
    # complemento. La constante deja libre el nivel final de cada parche.
    qt=np.linalg.svd(q,full_matrices=False)
    basis=qt[0][:,qt[1]>1.e-6]
    z=y-basis@(basis.T@y)
    bank=BANK-basis@(basis.T@BANK)
    norm=np.maximum(1.e-9,(bank**2).sum(0))
    coef=np.maximum(0.,bank.T@z)
    improvement=(coef**2).sum(1)/norm
    curve=improvement.reshape(-1,len(DURATIONS)).max(0)
    k=int(np.argmax(improvement))
    t=k%len(DURATIONS)
    amp=coef[k]/norm[k]
    zero=float((z*z).sum())
    residual=max(0.,zero-improvement[k])
    # Es una razón de energías regularizada, no una prueba F paramétrica.
    floor=.00001*z.size
    score=improvement[k]/(residual+floor)
    w=np.exp(np.clip((curve-improvement[k])/(floor+residual)*16.,-80,0))
    w/=w.sum()
    return [DURATIONS[t],score,float(amp.mean()),float(amp.std()),w@DURATIONS,
            float(np.sqrt(w@(DURATIONS-w@DURATIONS)**2)),float(np.sqrt(z.var())),
            float(np.sqrt(residual/z.size)),float((amp>0.).mean())]


def features(o):
    t=o['t']
    ix=np.clip(np.searchsorted(t,T),1,len(t)-1)
    u=np.clip((T-t[ix-1])/(t[ix]-t[ix-1]),0,1)[:,None,None]
    def resample(x):
        return x[ix-1]+u*(x[ix]-x[ix-1])
    y=resample(o['aligned'].astype(float))
    ref=resample(o['shaft'][:,:18].astype(float))
    check=resample(o['shaft'][:,SUPPORT].astype(float))
    def log(x):
        return np.log(x.clip(14.,244.)/255.)
    def contrast(x):
        return x[:,:,1]-x[:,:,0]
    def select(x):
        ok=((x>=14.)&(x<=244.)).all(-1)
        usable=(ok.mean(0)>.90)
        # Sustituir los cuadros saturados por la curva interpolada entre
        # observaciones válidas. Descartar parches sin soporte temporal.
        z=log(x)
        for k in np.flatnonzero(usable&~ok.all(0)):
            valid=ok[:,k]
            for j in range(3):
                z[:,k,j]=np.interp(T,T[valid],z[valid,k,j])
        return z,usable
    yp,s=select(y)
    cp,c=select(check)
    support=np.median(log(ref),axis=1)
    support-=support[-7:].mean(0)
    pos=resample(o['xy'][:,None])[:,0]/float(o['tip'][2])
    const=np.ones((len(T),1))
    proj=np.column_stack([const,pos-pos[-7:].mean(0),support])
    shaft=support[:,1]-support[:,0]
    data=[]
    for z,ok in ((yp,s),(cp,c)):
        raw=contrast(z)[:,ok]
        if not raw.shape[1]:
            data.extend([0.]*27)
            continue
        adjusted=raw-shaft[:,None]
        for signal,q in ((raw,const),(adjusted,const),(raw,proj)):
            data.extend(fit(signal,q))
    for x in [yp,cp,log(ref)]:
        # Comparación cromática y luminosa temprana, intermedia y tardía.
        delta=x-x[-7:].mean(0)
        for start,end in ((0,3),(3,7),(7,17),(17,30),(30,46)):
            v=delta[start:end].mean(0)
            data.extend(v.mean(0))
            data.extend(v.std(0))
    data.extend((s.mean(),c.mean(),pos.std(),support.std(),float(T[-1]<=t[-1])))
    v=np.array(data,dtype='f')
    if not np.isfinite(v).all():
        raise ValueError('Contraste no finito')
    return v


def one(path):
    with np.load(path) as f:
        o=dict(f)
    return (path.stem,str(o['digest']),features(o)) if usable(o) else None


def batch(b,s):
    paths=sorted((origin(b,s)/s/'cache').glob('*.npz'))
    if len(paths)!=length(s):
        raise ValueError('Faltan clips de '+s)
    with ProcessPoolExecutor(4) as pool:
        rows=[r for r in pool.map(one,paths,chunksize=10) if r is not None]
    keys,hashes,x=zip(*rows)
    folder=b/'perfiles'
    folder.mkdir(exist_ok=True)
    with (folder/(s+'.npz')).open('xb') as stream:
        np.savez(stream,keys=keys,hashes=hashes,x=np.stack(x))
    print('Perfiles',s,len(keys),flush=True)


def fit_models(b):
    values=[]
    y=[]
    for s in TRAIN:
        truth=read(origin(b,s)/s/'truth.jsonl',length(s))
        with np.load(b/'perfiles'/(s+'.npz')) as f:
            values.append(f['x'])
            for k,h in zip(f['keys'],f['hashes'],strict=True):
                if truth[k]['hash']!=h:
                    raise ValueError('Identidad incorrecta')
                y.append(0 if truth[k]['control'] else truth[k]['cfg']['t90'])
    x,y=np.concatenate(values),np.array(y)
    cls=ExtraTreesClassifier(n_estimators=192,min_samples_leaf=2,max_features=.18,class_weight='balanced',
                             random_state=30457,n_jobs=3).fit(x,y>0)
    reg=ExtraTreesRegressor(n_estimators=160,min_samples_leaf=3,max_features=.22,
                            random_state=30459,n_jobs=3).fit(x[y>0],y[y>0])
    cls.n_jobs=reg.n_jobs=1
    with (b/'perfil30.joblib').open('xb') as f:
        joblib.dump((cls,reg),f)


if __name__=='__main__':
    b=Path(sys.argv[1])
    for name in sys.argv[2:]:
        if name=='entrenar':
            fit_models(b)
        else:
            batch(b,name)
