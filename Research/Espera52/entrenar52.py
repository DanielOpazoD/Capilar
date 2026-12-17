"""Aprendizaje supervisado solo con manos históricas. Exportación de árboles numéricos."""
from hashlib import sha256
import numpy as np
from sklearn.ensemble import ExtraTreesClassifier,ExtraTreesRegressor
from entrenar49 import saveforest
from reloj49 import DEPTH,forest
from datos52 import retrieve
from banco52 import HERE,ROOT
from cinetica52 import describe
from modelos52 import LABELS

def label(r,at):
    # Una pausa antes de la reanudación comparte su clase con una detención.
    # No exigimos adivinar el desenlace oculto a partir de dos prefijos idénticos.
    t = at-r['start']
    if r['group']=='control' or r.get('variant')=='nulo':
        return 4
    if r['group']=='retoma':
        if t<=r['stop']:
            return 3
        if t<=r['resume']:
            return 2
        return 1
    if r['T'] is None:
        if r.get('variant')=='activo' or (t<r.get('stop',0.) and not r.get('smooth')):
            return 3
        return 2
    return 0 if t>=r['T']-1.e-7 else 3

def labels(rows,batch):
    obs = [r for r in rows for idx in r['reader']['ix']]
    goal = np.array([r['T'] or 0. for r in obs])
    start = np.array([r['start'] for r in obs])
    valid = (goal>0.)&(goal+start<=batch['at']+1.e-7)
    state = np.array([label(r,a) for r,a in zip(obs,batch['at'],strict=True)])
    return state,valid,goal

def train():
    rows,b = retrieve('curso')
    stage,valid,target = labels(rows,b)
    print('clases',np.bincount(stage),len(rows),flush=True)
    parts = [describe({k:a[i:i+192] for k,a in b.items()}) for i in range(0,len(stage),192)]
    x,f,_ = [np.vstack(q) for q in zip(*parts,strict=True)]
    base = b['has']
    data = [
        ('m',x,stage,192,3,.18),
        ('c',f[valid&(stage==0)],target[valid&(stage==0)],192,3,.29),
        ('r',f[valid&(stage==1)],target[valid&(stage==1)],240,2,.34),
        ('v',np.c_[x,b['g'][:,0,0]][base],valid[base],320,2,.26)]
    params = {}
    for j,(key,features,y,count,leaf,share) in enumerate(data):
        cls = key in ('m','v')
        fn = ExtraTreesClassifier if cls else ExtraTreesRegressor
        estimator = fn(n_estimators=count,min_samples_leaf=leaf,max_depth=DEPTH,
             max_features=share,random_state=5201+j,n_jobs=5).fit(features,y)
        p = saveforest(estimator,cls,key)
        test = features[::32]
        if key=='m':
            assert list(estimator.classes_)==list(range(len(LABELS)))
            tab = np.vstack([tree.tree_.value[:,0] for tree in estimator.estimators_])
            p['mv'] = (tab/tab.sum(1,keepdims=True)).astype('f')
            ref = estimator.predict_proba(test)
        else:
            ref = estimator.predict_proba(test)[:,1] if cls else estimator.predict(test)
        check = forest(test,p,key).mean(1)
        assert np.allclose(ref,check,atol=.00001)
        print(key,len(y),features.shape,flush=True)
        params.update(p)
    file = ROOT/'estado.npz'
    np.savez_compressed(file,**params)
    (HERE/'pesos.sha256').write_text(sha256(file.read_bytes()).hexdigest()+'  '+file.name+'\n')

if __name__=='__main__':
    train()
