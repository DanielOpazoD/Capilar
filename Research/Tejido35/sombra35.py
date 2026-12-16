"""Clasificador óptico adicional. No interviene en las decisiones del lector principal."""
from hashlib import sha256
import json
import sys
from pathlib import Path
import numpy as np
from sklearn.ensemble import ExtraTreesClassifier
from campos35 import ROOT,AXIS,source,TEST
from laboratorio35 import manifest,save,gather,report,join
from decidir35 import signals,load
from evaluar35 import apply

LEARN=('forma','aula','focos')


def features(bank):
    blocks=[]
    keys=None
    for mode in ['color','tejido']:
        with np.load(ROOT/'optica'/(bank+'-'+mode+'.npz')) as f:
            if keys is not None and not np.array_equal(keys,f['keys']):
                raise ValueError('Claves incompatibles')
            keys=f['keys']
            # Solo se usan canales locales y comparaciones con las referencias.
            z=f['z'][:,:,22:74]
            mask=f['mask']
        for a,b in [(.45,1.7),(1.7,4.),(4.,8.),(8.,12.)]:
            m=(mask*((AXIS>=a)&(AXIS<b)))[:,:,None]
            n=m.sum(1).clip(1.)
            mean=(z*m).sum(1)/n
            blocks.extend([mean, np.sqrt((((z-mean[:,None])**2)*m).sum(1)/n)])
    return keys,np.concatenate(blocks,1)


def train():
    x=[];y=[]
    for bank in LEARN:
        keys,z=features(bank)
        truth=manifest(bank)
        include=np.array([not truth[k].get('replica') for k in keys])
        x.append(z[include])
        y.extend([int(bool(truth[k]['T'])) for k in keys[include]])
    model=ExtraTreesClassifier(n_estimators=256,random_state=35095,min_samples_leaf=3,
                              max_features='sqrt',class_weight='balanced',n_jobs=2)
    model.fit(np.vstack(x),y)
    # Formato numérico reproducible. No cargar objetos serializados de Python.
    packed={}
    for i,tree in enumerate(model.estimators_):
        a=tree.tree_
        packed[str(i)]=np.column_stack([a.feature,a.threshold,a.children_left,a.children_right,
                                        a.value[:,0,1]/a.value[:,0].sum(1)])
    file=ROOT/'sombra.npz'
    np.savez_compressed(file,**packed)
    print('Formación',len(y),sum(y),sha256(file.read_bytes()).hexdigest(),flush=True)
    keys,z=features('elige')
    np.testing.assert_allclose(predict(z),model.predict_proba(z)[:,1],atol=1.e-7)


def predict(z):
    scores=[]
    with np.load(ROOT/'sombra.npz') as f:
        for k in f.files:
            a=f[k]
            ix=np.zeros(len(z),int)
            while True:
                q=a[ix]
                valid=q[:,2]>=0
                if not valid.any():
                    break
                v=q[valid]
                yes=z[valid,v[:,0].astype(int)]<=v[:,1]
                ix[valid]=np.where(yes,v[:,2],v[:,3]).astype(int)
            scores.append(a[ix,4])
    return np.mean(scores,0)


def compare(bank):
    rows=apply(gather(bank),load())
    use=[r for r in rows if 'obs' in r]
    keys,x=features(bank)
    if not np.array_equal(keys,[r['key'] for r in use]):
        raise ValueError('Orden incompatible')
    _,light,_,_=signals(join(use))
    for r,s,p in zip(use,light,predict(x),strict=True):
        if 'final' in r and not (s and p<.50):
            r['alternative']=r['final']
    return [r for r in rows if not r['rep']]


def stats(rows):
    missed=[r for r in rows if 'final' in r and 'alternative' not in r]
    return dict(original=report(rows,'final'),alternate=report(rows,'alternative'),
                lostHits=sum(bool(r['T']) and abs(r['T']-r['final'])<.50 for r in missed),
                blocked=[r['key'] for r in missed if not r['T']])


if __name__=='__main__':
    if '--formar' in sys.argv:
        train()
    else:
        a=sum((compare(bank) for bank in TEST),[])
        b=compare('destellos')
        out=dict(principal=stats(a),extra=stats(b),all=stats(a+b))
        save(ROOT/'sombra.json',out)
        print(out['all']['alternate'],out['all']['lostHits'])
