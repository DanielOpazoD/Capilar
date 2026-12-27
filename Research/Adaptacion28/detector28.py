"""Reconocer la coincidencia de reloj a partir de dos regiones de una grabación."""
from pathlib import Path
import sys
import joblib
import numpy as np
from sklearn.ensemble import ExtraTreesClassifier,HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score,brier_score_loss
from banco28 import PAIRS
from datos28 import features,TOTAL
from evaluar26 import read


def data(h,s):
    keys,hashes,x=features(h,s)
    rows=read(h/s/'truth.jsonl',TOTAL[s])
    if any(rows[k]['hash']!=a for k,a in zip(keys,hashes,strict=True)):
        raise ValueError('Correspondencia de la referencia')
    variants=np.array([rows[k]['variant'] for k in keys])
    keep=np.isin(variants,PAIRS)
    return x[keep],np.isin(variants[keep],['AA','BB'])


def light_score(models,x):
    return np.mean([m.predict_proba(x)[:,1] for m in models],axis=0)


def fit(h):
    x,y=data(h,'aprende')
    models=[make_pipeline(StandardScaler(),LogisticRegression(alpha=90.,max_iter=800)),
            ExtraTreesClassifier(n_estimators=320,min_samples_leaf=5,max_features=.12,
                                 n_jobs=3,random_state=28104),
            HistGradientBoostingClassifier(max_iter=95,max_leaf_nodes=10,l2_regularization=3.,
                                           learning_rate=.06,random_state=28105)]
    for m in models:
        m.fit(x,y)
    models[1].n_jobs=1
    with (h/'reloj.joblib').open('xb') as f:
        joblib.dump(models,f)
    print('Pares de relojes',len(y),sum(y),flush=True)
    if (h/'ajuste-luz.npz').exists():
        a,b=data(h,'ajuste')
        for m in [*[[v] for v in models],models]:
            p=light_score(m,a)
            print('Ajuste',len(p),roc_auc_score(b,p),brier_score_loss(b,p))


if __name__=='__main__':
    fit(Path(sys.argv[1]))
