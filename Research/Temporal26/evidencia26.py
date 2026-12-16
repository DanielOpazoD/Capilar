"""Segundo test de presencia. Sólo usa contrastes cromáticos, sin tiempos predichos."""
from pathlib import Path
import sys
import joblib
import numpy as np
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from evaluar26 import read,COUNTS


def features(x):
    if x.ndim!=3 or x.shape[1:]!=(201,97) or not np.isfinite(x).all():
        raise ValueError('Contrastes incompletos')
    # Ventanas fijas relativas a la salida. Quitar indicadores de ajuste, de
    # recorte y de energía de brillo para que esta prueba use sólo cromaticidad.
    idx=[1+32*i+j for i in range(3) for j in [*range(14),*range(21,28)]]
    z=x[:,:,idx]
    early=np.median(z[:,5:10],axis=1)
    mid=np.median(z[:,12:18],axis=1)
    later=np.median(z[:,24:36],axis=1)
    noise=np.std(z[:,124:160],axis=1)
    return np.column_stack((early,mid,later,early-mid,early-later,early/(.004+noise)))


def extract(root,s):
    with np.load(root/'espectral'/(s+'.npz')) as data:
        return data['keys'],data['hashes'],features(data['x'])


def labeled(root,s):
    keys,hashes,x=extract(root,s)
    labels=read(root/s/'truth.jsonl',COUNTS[s][1])
    if any(labels[k]['hash']!=h for k,h in zip(keys,hashes)):
        raise ValueError('Huella')
    return x,np.array([not labels[k]['control'] for k in keys])


def scores(models,x):
    return np.mean([m.predict_proba(x)[:,1] for m in models],axis=0)


def train(root):
    x,y=[np.concatenate(v) for v in zip(*(labeled(root,s) for s in ['aprender','contraste']))]
    models=[make_pipeline(StandardScaler(),LogisticRegression(alpha=1/.06,max_iter=1000,class_weight='balanced')),
            ExtraTreesClassifier(n_estimators=256,min_samples_leaf=3,max_features=.2,
                                 class_weight='balanced',random_state=26049,n_jobs=4)]
    for m in models:
        m.fit(x,y)
    models[1].n_jobs=1
    nulls,yy=labeled(root,'umbral')
    if yy.any():
        raise ValueError('Hay señales en la calibración de controles')
    cutoff=float(scores(models,nulls).max())
    print('Entrenamiento, controles y máximo',len(x),len(nulls),cutoff)
    joblib.dump((models,cutoff),root/'cromatico.joblib')


def rescue(p,b,conditioned,score,limit,chromatic,cutoff):
    if 'candidate' in b:
        return b['candidate']
    if p['old'] is not None or score<=limit or chromatic<=cutoff:
        return None
    if abs(p['net']-conditioned['net'])>=.50:
        return None
    return .5*(p['net']+conditioned['net'])


if __name__=='__main__':
    train(Path(sys.argv[1]))
