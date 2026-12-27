"""Contraste secundario del brillo con respecto al color de reposo de cada archivo."""
from pathlib import Path
from functools import lru_cache
import json
import sys
import joblib
import numpy as np
import torch
from sklearn.ensemble import HistGradientBoostingClassifier
from senal30 import AXIS,TRAIN
from datos30 import records
from predecir30 import estimates


def contrasts(x):
    if x.shape[1:]!=(len(AXIS),124) or not np.isfinite(x).all():
        raise ValueError('Serie incompatible')
    # En la representación de 30 hay 15 columnas de referencia y dos bloques
    # de 34 por pulpejo. El contexto final incluye el log RGB de reposo.
    ref=x[:,:,:3]
    distal=x[:,:,3:6]
    core=x[:,:,15:18]
    ring=x[:,:,18:21]
    centered=x[:,:,49:52]
    level=x[:,0,-10:-7]
    # Para una pequeña contribución de luz blanca aditiva en RGB lineal,
    # el cambio logarítmico relativo depende del inverso del color de base.
    # Se aproximan dos respuestas. La cámara y el tono real son desconocidos.
    basis=[]
    for gamma in [1.,2.2]:
        light=np.exp(-gamma*level)
        dr=light[:,1]-light[:,0]
        db=light[:,2]-light[:,0]
        norm=np.sqrt(db**2+dr**2+.05)
        basis.append((db/norm,dr/norm))
    slices=[(AXIS>=a)&(AXIS<c) for a,c in [(.375,.875),(.875,1.75),(1.75,3.25),
                                          (3.25,6.),(6.,10.),(10.,13.1)]]
    pieces=[level,x[:,0,-7:-1]]
    for z in (core,core-ref,core-distal,core-ring,centered-ref,ring-ref):
        r,g,b=z.transpose(2,0,1)
        u=g-r
        v=b-r
        residuals=[a[:,None]*u-h[:,None]*v for a,h in basis]
        signals=np.stack([r,u,v,*residuals],axis=2)
        means=[signals[:,mask].mean(1) for mask in slices]
        # Incorporar dirección, variación al final y cambio relativo al ruido.
        noise=np.std(np.diff(signals[:,AXIS>=7.],axis=1),axis=1)
        amp=means[0]-means[-1]
        parts=means+[noise,amp/(noise+.012),amp/np.maximum(.025,np.linalg.norm(amp,axis=1,keepdims=True))]
        pieces.extend(parts)
    return np.column_stack(pieces)


def contrast(x):
    return np.vstack([contrasts(x[i:i+256]) for i in range(0,len(x),256)])


def develop(b):
    fields=[]
    y=[]
    for s in TRAIN:
        rows,x=records(b,s)
        y.extend(int(not r['control']) for r in rows)
        fields.append(contrast(x))
    engine=HistGradientBoostingClassifier(max_iter=128,max_leaf_nodes=10,l2_regularization=1.2,
                                         learning_rate=.075,early_stopping=False,random_state=30550)
    engine.fit(np.vstack(fields),y)
    with (b/'brillo30.joblib').open('xb') as f:
        joblib.dump(engine,f,compress=3)
    # Elegir exclusivamente con el banco de selección. Los controles de
    # calibración se usan una sola vez para el máximo por familia.
    def scores(s):
        rows,x=records(b,s)
        p=engine.decision_function(contrast(x))
        q=estimates(b,x)[1][:,1]
        ok=np.array([not r['control'] for r in rows])
        return p,q,ok
    p,q,ok=scores('elige30')
    # Cuanto mayor el peso, más cuenta la evidencia espacial independiente.
    weights=[.20,.40,.65,1.,1.5]
    table=[]
    for weight in weights:
        z=q+weight*p
        cuts=np.quantile(z[~ok],[1.,.99,.97],method='higher')
        sensitivity=(z[ok,None]>cuts).mean(0)
        table.append(dict(weight=weight,sensitivity=sensitivity.tolist(),
                          utility=float(sensitivity@[.50,.35,.15])))
    weight=max(table,key=lambda r:r['utility'])['weight']
    p,q,ok=scores('cal30')
    z=q+weight*p
    cut=float(z[~ok].max())
    meta=dict(weight=weight,cut=cut,compare=table,training=len(y),calibration=int(ok.sum()),
              read=int((z[ok]>cut).sum()),fp=int((z[~ok]>cut).sum()))
    with (b/'brillo30.json').open('x') as f:
        print(json.dumps(meta,allow_nan=False,indent=2),file=f)
    print(meta,flush=True)


@lru_cache(maxsize=2)
def load(b):
    return joblib.load(b/'brillo30.joblib'),json.loads((b/'brillo30.json').read_text())


def passes(b,x,score):
    model,p=load(b)
    return score+p['weight']*model.decision_function(contrast(x))>p['cut']


if __name__=='__main__':
    torch.set_num_threads(2)
    develop(Path(sys.argv[1]))
