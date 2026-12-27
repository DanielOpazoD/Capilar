"""Detector cromático previo a la estimación de tiempo. Sin etiquetas de cámara."""
import sys
from pathlib import Path
import joblib
import numpy as np
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from evaluar26 import read
from entrenar27 import SOURCES


def evidence(x):
    if x.shape[1:]!=(201,92):
        raise ValueError('Dimensiones de observación incorrectas')
    # Contraste en densidad verde-rojo, azul-rojo y eje cromático ortogonal.
    use=[offset+i for offset in (0,36) for i in range(18)]
    z=x[:,:,use]
    early=np.median(z[:,5:10],axis=1)
    middle=np.median(z[:,12:21],axis=1)
    later=np.median(z[:,26:46],axis=1)
    uncertainty=.004+np.std(z[:,128:159],axis=1)
    return np.column_stack([early,middle,later,early-middle,early-later,early/uncertainty,
                            np.std(z[:,6:22],axis=1),np.mean(z[:,8:26],axis=1)/uncertainty])


def labels(z,w,s):
    data=read((z if s=='estudio' else w)/s/'truth.jsonl',SOURCES[s])
    with np.load(z/(s+'.npz')) as f:
        if any(data[k]['hash']!=h for k,h in zip(f['keys'],f['hashes'],strict=True)):
            raise ValueError('Huellas distintas en la entrada')
        return evidence(f['x']),np.array([not data[k]['control'] for k in f['keys']])


def vote(models,x):
    return np.mean([m.predict_proba(x)[:,1] for m in models],axis=0)


def fit(z,w):
    x,y=[np.concatenate(p) for p in zip(*(labels(z,w,k) for k in ['contraste','aprender','estudio']))]
    models=[make_pipeline(StandardScaler(),LogisticRegression(alpha=22.,max_iter=900,class_weight='balanced')),
            ExtraTreesClassifier(n_estimators=256,min_samples_leaf=4,class_weight='balanced',max_features=.20,
                                 n_jobs=3,random_state=27047)]
    for model in models:
        model.fit(x,y)
    models[1].n_jobs=1
    joblib.dump(models,z/'evidencia.joblib')
    print('Detector',len(y),sum(y),sum(~y))


if __name__=='__main__':
    fit(*map(Path,sys.argv[1:3]))
