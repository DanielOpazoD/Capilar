"""Entrenamiento y elección del veto definidos antes del ensayo con luz de color."""
from hashlib import sha256
import numpy as np
from sklearn.ensemble import ExtraTreesClassifier
from campos35 import read
from decidir35 import load,signals
from evaluar35 import apply
from laboratorio35 import manifest,save,gather,join
from arboles35 import store,predict
from tinte35 import features,FILE,POLICY

LEARN=('forma','focos','luzForma')


def data(bank):
    if bank not in (*LEARN,'elige'):
        raise ValueError('Banco fuera del desarrollo del filtro')
    keys,hashes,x=read(bank)
    truth=manifest(bank)
    assert all(truth[k]['sha256']==h for k,h in zip(keys,hashes,strict=True))
    ix=np.array([not truth[k]['replica'] for k in keys])
    z=np.concatenate([features(v) for v in np.array_split(x[ix],(ix.sum()+31)//32)])
    return keys[ix],z,[int(bool(truth[k]['T'])) for k in keys[ix]]


def train():
    if FILE.exists() or POLICY.exists():
        raise FileExistsError('Ya existe un filtro de luz de color')
    x=[]
    y=[]
    for bank in LEARN:
        _,z,t=data(bank)
        x.append(z)
        y.extend(t)
    model=ExtraTreesClassifier(n_estimators=384,random_state=35201,min_samples_leaf=3,
                              max_features='sqrt',class_weight='balanced',n_jobs=2)
    model.fit(np.vstack(x),y)
    keys,v,_=data('elige')
    store(model,FILE)
    score=predict(v,FILE)
    np.testing.assert_allclose(score,model.predict_proba(v)[:,1],atol=1.e-7)
    cal=[r for r in apply(gather('elige'),load()) if 'obs' in r and not r['rep']]
    assert np.array_equal(keys,[r['key'] for r in cal])
    light=signals(join(cal))[1]
    pos=np.array(['final' in r and bool(r['T']) for r in cal])
    cut=min(.5,float(score[pos&light].min()))
    out=dict(hash=sha256(FILE.read_bytes()).hexdigest(),floor=cut,training=len(y),
             positive=sum(y),eligible=int((pos&light).sum()),features=v.shape[1])
    save(POLICY,out)
    print(out)


if __name__=='__main__':
    train()
