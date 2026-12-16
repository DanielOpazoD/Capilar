"""Las vistas de una misma mano nunca se reparten entre pliegues."""
import json
import time
from collections import Counter
import numpy as np
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.linear_model import HuberRegressor
from arbol45 import matrix,NAMES,infer
from banco45 import ROOT,save
from observaciones45 import rows
from descriptores45 import vectorize
from politica44 import config,timeline


def prepare(name):
    data = []
    cfg = config()
    for r,seq,w,v,m,z in rows(name):
        original = list(timeline(seq,w,v,cfg))[-1]['event']
        records = vectorize(seq,m,z,cfg['prior']['prior']['beta'])
        for k,h in records.items():
            x = next(a for a in seq if a['m']['tick']==int(k))
            state = (w or {}).get('guard',{}).get(k)
            gate = v.get(k)
            h.update(at=int(k),veto=gate,rest=x.get('rest'),guard=state)
        data.append(dict(r=r,original=original,views=list(records.values())))
    return data


def fit(data):
    samples,targets,weights,errors = [],[],[],[]
    for row in data:
        r,visits = row['r'],row['views']
        for v in visits:
            after = v['at']-r['start']-r['T'] if r['T'] else -100.
            samples.append(v)
            targets.append(int(after>=max(1.,.12*(r['T'] or 0.))))
            weights.append((2. if r['group']=='parcial' else 1.)/max(4,len(visits))**.5)
            errors.append(r['T']-v['t'] if after>=1. else np.nan)
    names = sorted(set().union(*(s['data'] for s in samples)))
    x = matrix(samples,names)
    forest = ExtraTreesClassifier(n_estimators=176,max_depth=9,min_samples_leaf=10,
                    max_features=.28,n_jobs=2,random_state=4503)
    forest.fit(x,targets,sample_weight=weights)
    T = [e.tree_ for e in forest.estimators_]
    def pad(v,fill=0):
        return np.pad(v,(0,max(t.node_count for t in T)-len(v)),constant_values=fill)
    def children(branch,t):
        return pad(np.where(branch<0,np.arange(t.node_count),branch))
    model = dict(columns=np.asarray(names),feat=np.stack([pad(np.maximum(t.feature,0)) for t in T]),
             threshold=np.stack([pad(t.threshold) for t in T]),
             left=np.stack([children(t.children_left,t) for t in T]),
             right=np.stack([children(t.children_right,t) for t in T]),
             values=np.stack([pad(t.value[:,0,1]/t.value[:,0].sum(1).clip(1.e-9)) for t in T]))
    use = np.isfinite(errors)
    y = np.asarray(errors)[use]
    x2 = matrix(samples,NAMES)[use].astype(float)
    mu = np.median(x2,0)
    sd = np.maximum(.001,np.std(x2,0))
    reg = HuberRegressor(epsilon=1.2,alpha=30.,max_iter=800)
    reg.fit(((x2-mu)/sd).clip(-2.5,2.5),y,sample_weight=np.array(weights)[use])
    model.update(mu=mu,sd=sd,coef=reg.coef_,base=reg.intercept_)
    subset = [dict(v) for v in samples[:180]]
    infer(subset,model)
    assert np.allclose([q['score'] for q in subset],forest.predict_proba(x[:180])[:,1])
    return model


def run():
    if (ROOT/'regla.json').exists():
        raise FileExistsError('Regla sellada')
    data = prepare('desarrollo')
    hands = sorted(set(v['r']['seed'] for v in data))
    folds = {int(s):j%6 for j,s in enumerate(np.random.default_rng(453).permutation(hands))}
    print(len(data),len(hands),sum(len(row['views']) for row in data),flush=True)
    for i in range(6):
        train = [v for v in data if folds[v['r']['seed']]!=i]
        subset = [v for v in data if folds[v['r']['seed']]==i]
        model = fit(train)
        infer([v for row in subset for v in row['views']],model)
        print('pliegue',i,len(subset),flush=True)
    save(ROOT/'pliegues.json',data)
    np.savez(ROOT/'paso.npz',**fit(data))


if __name__=='__main__':
    run()
