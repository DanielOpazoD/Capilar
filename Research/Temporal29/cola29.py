"""Ajuste de la cola por proyección de plantillas. Sólo usa observaciones de video."""
from pathlib import Path
import sys
import numpy as np
import joblib
from sklearn.ensemble import ExtraTreesRegressor,HistGradientBoostingRegressor
from aprender29 import TRAIN27,TRAIN28
from evaluar26 import read

# Ventanas de 0,25 s. El reloj sigue anclado en la retirada.
GRID=np.arange(5,201).reshape(-1,4)/16.
T=np.arange(.60,11.01,.20)


def basis():
    u=GRID[None,:,:]/T[:,None,None]
    atoms=[10**(-u**k) for k in (.72,.88,1.,1.30,1.68,1.95)]
    # Dos familias de descensos con una cola sostenida y cruce en u=1.
    for frac,rate in [(.45,4.5),(.69,5.4)]:
        slow=-np.log((.10-frac*np.exp(-rate))/(1.-frac))
        atoms.append(frac*np.exp(-rate*u)+(1.-frac)*np.exp(-slow*u))
    # Eliminar la constante libre. La amplitud se perfila analíticamente
    # para cada canal, con signo positivo y la misma referencia temporal.
    a=np.stack(atoms).mean(-1)
    a-=a.mean(-1,keepdims=True)
    return a/np.linalg.norm(a,axis=-1,keepdims=True)


def curves(x,plain):
    def bins(a):
        return a[:,5:201].reshape(len(a),49,4,-1).mean(2)
    a,b=bins(x),bins(plain)
    def color(d,i):
        return .65*d[:,:,i+1]+.35*d[:,:,i+2]-d[:,:,i]
    center=color(a,30)
    edge=color(a,33)
    return np.stack([center,edge,a[:,:,3],a[:,:,9],a[:,:,27],a[:,:,1],
                     center-edge,color(b,30),b[:,:,3],b[:,:,27]],axis=1).astype(float)


def features(x,plain):
    y=curves(x,plain)
    y-=y.mean(2,keepdims=True)
    norm=np.linalg.norm(y,axis=2)
    z=y/np.maximum(norm[:,:,None],.001)
    a=basis()
    fit=z@a.reshape(-1,y.shape[-1]).T
    fit=np.maximum(fit.reshape(len(y),y.shape[1],len(a),len(T)),0.)**2
    # Conservar tanto los canales individuales como un ajuste conjunto
    # de los seis primeros contrastes para comparar su concordancia.
    pooled=fit[:,:6].mean(axis=1,keepdims=True)
    fit=np.concatenate([fit,pooled],axis=1)
    index=np.argmax(fit,axis=3)
    score=np.max(fit,axis=3)
    top=score.max(2)
    best=np.take_along_axis(T[index],score.argmax(2)[:,:,None],axis=2)[:,:,0]
    advantage=score[:,:,6:].max(2)-score[:,:,:6].max(2)
    windows=np.stack([z[:,:,a:b].mean(2) for a,b in [(0,2),(2,4),(4,7),(7,11),
                                                      (11,16),(16,23),(23,31),(31,39),(39,49)]],axis=2)
    descriptors=[best,top,advantage,T[index],score,norm,windows,np.diff(windows,axis=2)]
    result=np.column_stack([v.reshape(len(x),-1) for v in descriptors]).astype('f')
    if not np.isfinite(result).all():
        raise ValueError('Cola no finita')
    return result


def extract(root,s):
    with np.load(root/(s+'.npz')) as f:
        keys=f['keys'].tolist()
        hashes=f['hashes'].tolist()
        a,b=f['x'],f['plain']
    if len(set(keys))!=len(a) or a.shape!=b.shape:
        raise ValueError('Campos desalineados')
    x=np.concatenate([features(a[i:i+96],b[i:i+96]) for i in range(0,len(a),96)])
    return keys,hashes,x


def train(g,h):
    X=[]
    Y=[]
    for root,counts in [(h.parent/'r27',TRAIN27),(h,TRAIN28),(g,{'ritmos':2160})]:
        for s,n in counts.items():
            keys,digests,x=extract(root,s)
            labels=read(root/s/'truth.jsonl',n)
            if any(labels[k]['hash']!=d for k,d in zip(keys,digests,strict=True)):
                raise ValueError('Serie sin correspondencia')
            for i,k in enumerate(keys):
                if not labels[k]['control']:
                    X.append(x[i])
                    Y.append(labels[k]['cfg']['t90'])
    X,Y=np.stack(X),np.array(Y)
    print(X.shape,flush=True)
    forest=ExtraTreesRegressor(n_estimators=210,min_samples_leaf=3,max_features=.18,
                               n_jobs=2,random_state=29461).fit(X,Y)
    forest.n_jobs=1
    robust=HistGradientBoostingRegressor(loss='absolute_error',max_iter=185,max_leaf_nodes=16,
                                        early_stopping=False,learning_rate=.066,l2_regularization=1.5,
                                        random_state=29463).fit(X,Y)
    with (g/'cola.joblib').open('xb') as f:
        joblib.dump((forest,robust),f)
    print('Cola entrenada',flush=True)


def score(model,x):
    return np.stack([m.predict(x) for m in model],axis=1)


def batch(g,s):
    keys,hashes,x=extract(g,s)
    v=score(joblib.load(g/'cola.joblib'),x)
    with (g/s/'cola.npz').open('xb') as f:
        np.savez(f,keys=keys,hashes=hashes,values=v)
    print(s,len(keys),flush=True)


if __name__=='__main__':
    g,h=map(Path,sys.argv[1:3])
    for s in sys.argv[3:]:
        if s=='entrenar':
            train(g,h)
        else:
            batch(g,s)
