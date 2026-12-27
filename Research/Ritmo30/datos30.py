"""Las etiquetas entran en entrenamiento y evaluación, nunca en inferencia."""
import numpy as np
from evaluar26 import read
from banco30 import deficit
from fisica import remaining
from senal30 import AXIS,TRAIN,origin,file,length


def load(b,s):
    with np.load(file(b,s)) as f:
        keys=f['keys'].tolist()
        hashes=f['hashes'].tolist()
        x=f['x']
    if len(set(keys))!=len(keys) or len(x)!=len(keys) or not np.isfinite(x).all():
        raise ValueError('Serie inválida')
    return keys,hashes,x


def records(b,s):
    rows=read(origin(b,s)/s/'truth.jsonl',length(s))
    keys,hashes,x=load(b,s)
    if any(rows[k]['hash']!=sha for k,sha in zip(keys,hashes,strict=True)):
        raise ValueError('Cruce incompatible entre señales y referencias')
    return [rows[k] for k in keys],x


def labels(row):
    T=row['cfg']['t90']
    if row['control']:
        return 0.,np.zeros(len(AXIS))
    if row.get('shared'):
        d=np.array([deficit(t,row) for t in AXIS])
    elif row.get('curve')=='variable':
        a,k=row['fraction'],row['fast']
        h=-np.log((.1-a*np.exp(-k))/(1.-a))
        d=a*np.exp(-k*AXIS/T)+(1.-a)*np.exp(-h*AXIS/T)
    else:
        d=remaining(AXIS,T,row['cfg']['shape'])
    return T,d


def train_data(b,names=None):
    x=[]
    y=[]
    groups={}
    shared=[]
    seen=set()
    for s in names or TRAIN:
        if s not in TRAIN:
            raise ValueError('Sólo se permiten bancos de formación')
        rows,fields=records(b,s)
        x.append(fields)
        for r in rows:
            if r['key'] in seen:
                raise ValueError('Video repetido')
            seen.add(r['key'])
            groups.setdefault((s,r['group']),[]).append(len(y))
            y.append(labels(r))
            shared.append(r.get('shared',False))
    t,d=zip(*y,strict=True)
    return np.concatenate(x),np.array(t,'f'),np.array(d,'f'),list(groups.values()),np.array(shared)
