"""Filtro secundario de luz sin recuperación. Nunca genera tiempos adicionales."""
from pathlib import Path
import sys
import json
import joblib
import numpy as np
from sklearn.ensemble import ExtraTreesClassifier,HistGradientBoostingClassifier
from evaluar26 import read
from datos28 import features,TOTAL
from veto27 import score

TRAIN={'examen':2100,'interferencia':576,'reto':720,'visibilidad':720,'umbral':432,'aprende':1800}


def input_data(h,z,s):
    keys,hashes,x=features(h,s)
    root=h if s in TOTAL and s not in ('reto','visibilidad') else z
    with np.load(root/(s+'-fuente.npz')) as f:
        if keys!=f['keys'].tolist() or hashes!=f['hashes'].tolist():
            raise ValueError('Los videos del detector de señal han cambiado')
        rgb=f['x']
    return keys,hashes,x,rgb


def samples(h,z,s,n):
    rows=read((h if s=='aprende' else z)/s/'truth.jsonl',n)
    keys,hashes,x,rgb=input_data(h,z,s)
    if any(rows[k]['hash']!=v for k,v in zip(keys,hashes,strict=True)):
        raise ValueError('Etiquetas distintas')
    return np.column_stack([x,rgb]),np.array([not rows[k]['control'] for k in keys])


def support(models,x,rgb):
    data=np.column_stack([x,rgb])
    return np.mean([m.predict_proba(data)[:,1] for m in models],axis=0)


def fit(h,z):
    a,y=[np.concatenate(data) for data in zip(*(samples(h,z,s,n) for s,n in TRAIN.items()))]
    models=[ExtraTreesClassifier(n_estimators=300,min_samples_leaf=4,class_weight='balanced',
                                 max_features=.11,n_jobs=4,random_state=28181),
            HistGradientBoostingClassifier(max_iter=130,max_leaf_nodes=14,learning_rate=.07,
                                           l2_regularization=3.,class_weight='balanced',random_state=28182)]
    for m in models:
        m.fit(a,y)
    models[0].n_jobs=1
    keys,hashes,x,rgb=input_data(h,z,'escala')
    base=read(h/'escala/pred27.jsonl',TOTAL['escala'])
    prob=support(models,x,rgb)
    values=[float(p) for k,p in zip(keys,prob,strict=True) if 'combined' in base[k]]
    if len(values)<100 or any(base[k]['hash']!=v for k,v in zip(keys,hashes,strict=True)):
        raise ValueError('Calibración no reproducible')
    info=dict(train=len(y),signal=int(y.sum()),controls=int((~y).sum()),n=len(values),
              limit=float(np.quantile(values,.02)),strict=float(np.quantile(values,.10)))
    with (h/'veto.joblib').open('xb') as f:
        joblib.dump((models,info),f)
    print(info,flush=True)


def attach(h,z,s,rows):
    keys,hashes,x,rgb=input_data(h,z,s)
    earlier,threshold=joblib.load(z/'fuente.joblib')
    models,info=joblib.load(h/'veto.joblib')
    evidence=dict(zip(keys,zip(hashes,score(earlier,rgb),support(models,x,rgb),strict=True),strict=True))
    for r in rows:
        p=r['p']
        if 'combined' not in p:
            continue
        digest,old,new=evidence[r['key']]
        if digest!=r['hash']:
            raise ValueError('El detector ha cambiado de escena')
        apply(p,old,new,threshold,info)


def apply(p,old,new,threshold,info):
    p.update(signal=float(new),signal27=float(old))
    if old>=threshold['cuts']['cauto']:
        p['27B']=p['combined']
    if new>=info['limit']:
        p['guarded']=p['adapted']
        if '27B' in p:
            p['both']=p['adapted']
    if new>=info['strict']:
        p['strict']=p['adapted']


if __name__=='__main__':
    fit(*map(Path,sys.argv[1:3]))
