"""28B. Separar evidencia de foco sobre la punta y concordancia temporal de luz."""
from pathlib import Path
import json
import math
import sys

import joblib
import numpy as np
from sklearn.ensemble import ExtraTreesClassifier,HistGradientBoostingClassifier
from veto28 import TRAIN,input_data,support
from evaluar26 import read
from replica28 import register,FRESH
from datos28 import TOTAL

# Etiquetas de entrenamiento del foco sobre la yema. En aplicación sólo se
# entregan al modelo observaciones de color y movimiento.
LOCAL={'examen':{'ceroLocal'},'interferencia':{'punta','nuloPunta'},
       'umbral':{'foco','nulo'},'reto':{'foco','nulo'},
       'visibilidad':{'local','compartido','distinto','localNulo','compartidoNulo','distintoNulo'},
       'aprende':{'AA','AB','BA','BB','A0','AA_n','AB_n','A0_n'}}
TAGS=('context','half','onlyP','onlyS')
FILTERS=('guardB','strictB','doubleB')


def samples(h,z,s):
    truth=read((h if s=='aprende' else z)/s/'truth.jsonl',TRAIN[s])
    keys,hashes,x,rgb=input_data(h,z,s)
    if any(truth[k]['hash']!=d for k,d in zip(keys,hashes,strict=True)):
        raise ValueError('Muestras desalineadas')
    return np.column_stack([x,rgb]),np.array([truth[k]['variant'] in LOCAL[s] for k in keys])


def fit(h,z):
    x,y=[np.concatenate(v) for v in zip(*(samples(h,z,s) for s in LOCAL))]
    models=[ExtraTreesClassifier(n_estimators=300,min_samples_leaf=4,class_weight='balanced',
                                 max_features=.11,n_jobs=4,random_state=28351),
            HistGradientBoostingClassifier(max_iter=130,max_leaf_nodes=14,learning_rate=.07,
                                           l2_regularization=3.,class_weight='balanced',random_state=28352)]
    for m in models:
        m.fit(x,y)
    models[0].n_jobs=1
    return models,dict(train=len(y),local=int(y.sum()),sources=list(LOCAL))


def apply(p,focus,x):
    if 'adapted' not in p:
        return
    # 594 rasgos, los 14 últimos describen la disponibilidad de color,
    # la dispersión del campo y el movimiento. Tres canales por región.
    if x.shape!=(594,) or not np.isfinite(x).all():
        raise ValueError('Campo óptico inválido')
    clipped=bool(min(x[-11:-8])<.50)
    c=p['shared']
    q=float(focus)
    if not (0<=c<=1 and 0<=q<=1):
        raise ValueError('Índice óptico inválido')
    p.update(focus=q,clipped=clipped)
    if clipped:
        c,q=0.,1.
    p.update(localWeight=q,shaftWeight=q*c,baseWeight=1.-q,pulpWeight=q*(1.-c))
    a,b=p['pOnly'],p['sOnly']
    for name,w in zip(TAGS,[c,.5,0.,1.],strict=True):
        p[name]=a if clipped else (1.-q)*p['combined']+q*(a+w*(b-a))
    for name,f in zip(FILTERS,['guarded','strict','both'],strict=True):
        if f in p:
            p[name]=p['context']


def predict(h,z,s,models):
    pred=read(h/s/'pred28.jsonl',TOTAL[s])
    keys,hashes,x,rgb=input_data(h,z,s)
    for k,d,v,a in zip(keys,hashes,support(models,x,rgb),x,strict=True):
        if pred[k]['hash']!=d:
            raise ValueError('Entrada óptica distinta')
        apply(pred[k],v,a)
    if any(('context' in p)!=('combined' in p) for p in pred.values()):
        raise ValueError('Cambió la admisión')
    return pred


def bounds(p,info):
    if 'context' not in p:
        return None,None
    r=p['scale28']*info['factor']
    return max(0.,p['context']-r),p['context']+r


def train(h,z):
    models,info=fit(h,z)
    s='recalibrar'
    pred=predict(h,z,s,models)
    truth=read(h/s/'truth.jsonl',TOTAL[s])
    if any(r['control'] or r['hash']!=pred[k]['hash'] for k,r in truth.items()):
        raise ValueError('Banco de calibración equivocado')
    d=sorted(abs(p['context']-truth[k]['cfg']['t90'])/p['scale28'] for k,p in pred.items() if 'context' in p)
    if len(d)<100:
        raise ValueError('Calibración insuficiente')
    rank=math.ceil(.9*(1+len(d)))
    info.update(nCal=len(d),rank=rank,factor=d[rank-1])
    with (h/'contexto.joblib').open('xb') as f:
        joblib.dump(models,f)
    with (h/'modeloB.json').open('x') as f:
        print(json.dumps(info,indent=2,allow_nan=False),file=f)
    print(info,flush=True)


def write(h,z):
    models=joblib.load(h/'contexto.joblib')
    for s in FRESH:
        pred=predict(h,z,s,models)
        with (h/s/'pred28B.jsonl').open('x') as f:
            for p in pred.values():
                print(json.dumps(p,allow_nan=False),file=f)


if __name__=='__main__':
    register()
    {'entrenar':train,'predecir':write}[sys.argv[3]](*map(Path,sys.argv[1:3]))
