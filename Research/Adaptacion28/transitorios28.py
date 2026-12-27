"""28C. Contrastar cambios de luz más breves que el decaimiento de fondo."""
from pathlib import Path
import sys
import json
import joblib
import numpy as np
from scipy.ndimage import gaussian_filter1d
from sklearn.ensemble import ExtraTreesClassifier,HistGradientBoostingClassifier
from datos28 import TOTAL
from evaluar26 import read
from destellos28 import register
import contexto28


def descriptor(pairs):
    """Contrastes en el registro de 16 Hz, sin mover un reloj respecto al otro."""
    if pairs.shape[1:]!=(2,201,84) or not np.isfinite(pairs).all():
        raise ValueError('Registro de zonas inválido')
    # Densidad aparente, luz linealizada y proyección ortogonal al cambio
    # cromático aproximado del pulpejo. Centro, periferia y diferencia.
    fields=np.concatenate([pairs[:,:,:,j:j+9] for j in [0,27,54]],axis=3)
    summary=[]
    for short,long in [(1.4,4.),(3.,10.),(6.,17.)]:
        band=gaussian_filter1d(fields,short,axis=2)-gaussian_filter1d(fields,long,axis=2)
        # Recortar los bordes del seguimiento y la retirada.
        a,b=band[:,0,16:169],band[:,1,16:169]
        def norm(x):
            return np.sqrt(np.sum(x*x,axis=1)+1.e-5)
        def cosine(x,y):
            return np.sum(x*y,axis=1)/(norm(x)*norm(y))
        ia=np.argmax(abs(a),axis=1)
        ib=np.argmax(abs(b),axis=1)
        strengthA,strengthB=norm(a),norm(b)
        summary.extend([cosine(a,b),cosine(abs(a),abs(b)),cosine(np.diff(a,axis=1),np.diff(b,axis=1)),
                        np.abs(ia-ib)/16.,strengthA,strengthB,np.max(abs(a),1),np.max(abs(b),1)])
    return np.column_stack(summary).astype('f')


def load(h,s):
    with np.load(h/(s+'-par.npz')) as f:
        keys,digests=f['keys'].tolist(),f['hashes'].tolist()
        x=f['x']
    if len(set(keys))!=len(x):
        raise ValueError('Faltan señales o hay repetidos')
    return keys,digests,np.concatenate([descriptor(x[j:j+48]) for j in range(0,len(x),48)])


def examples(h,s):
    keys,hashes,x=load(h,s)
    rows=read(h/s/'truth.jsonl',TOTAL[s])
    if any(rows[k]['hash']!=d for k,d in zip(keys,hashes,strict=True)):
        raise ValueError('Se alteró el banco de desarrollo')
    # La clase 0 significa ausencia de pulso extra en el simulador.
    tags=[rows[k]['variant'] for k in keys]
    return x,np.array([0 if s=='aprende' else 1+int(t[0]==t[1]) for t in tags])


def train(h):
    x,y=[np.concatenate(v) for v in zip(examples(h,'aprende'),examples(h,'destellos'))]
    models=[ExtraTreesClassifier(n_estimators=300,min_samples_leaf=4,class_weight='balanced',
                                 max_features=.1,random_state=28431,n_jobs=4),
            HistGradientBoostingClassifier(max_iter=84,max_leaf_nodes=10,learning_rate=.07,
                                           l2_regularization=3.,class_weight='balanced',random_state=28432)]
    for m in models:
        m.fit(x,y)
    models[0].n_jobs=1
    print(x.shape,np.bincount(y),flush=True)
    with (h/'pulso.joblib').open('xb') as f:
        joblib.dump(models,f)


def scores(models,x):
    return np.mean([m.predict_proba(x) for m in models],axis=0)


def adjust(p,q):
    if len(q)!=3 or min(q)<0 or not np.isclose(sum(q),1.):
        raise ValueError('Estados de luz incompatibles')
    p.update(flash=float(q[1]+q[2]),sharedC=float(q[2]+p['shared']*q[0]))
    if 'context' in p:
        w=0. if p['clipped'] else p['localWeight']*p['sharedC']
        p.update(shaftC=w,transient=p['context']+(w-p['shaftWeight'])*(p['sOnly']-p['pOnly']))
        for name,f in [('guardC','guardB'),('strictC','strictB'),('doubleC','doubleB')]:
            if f in p:
                p[name]=p['transient']


def write(h,z):
    s='repuntes'
    pred=contexto28.predict(h,z,s,joblib.load(h/'contexto.joblib'))
    keys,hashes,x=load(h,s)
    for k,d,q in zip(keys,hashes,scores(joblib.load(h/'pulso.joblib'),x),strict=True):
        if pred[k]['hash']!=d:
            raise ValueError('Huella inválida')
        adjust(pred[k],q)
    if any(('transient' in p)!=('combined' in p) for p in pred.values()):
        raise ValueError('Cambió la admisión')
    with (h/s/'pred28C.jsonl').open('x') as f:
        for p in pred.values():
            print(json.dumps(p,allow_nan=False),file=f)


if __name__=='__main__':
    register()
    h,z=map(Path,sys.argv[1:3])
    if sys.argv[3]=='entrenar':
        train(h)
    elif sys.argv[3]=='predecir':
        write(h,z)
    else:
        raise ValueError('Modo desconocido')
