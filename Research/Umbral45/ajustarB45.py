"""La primera prueba abierta pasa a desarrollo de la variante B. Gradual sigue cerrada."""
import json
from collections import defaultdict
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesRegressor
from banco45 import ROOT,records,save
from pausa45 import evidence,contrast,regress,rank
from politica45 import observations
from entradas45 import prior_seq


def dataset():
    h = json.loads((ROOT/'pliegues.json').read_text())
    rows = json.loads((ROOT/'brusca'/'resultados.json').read_text())
    for r in rows:
        p = r.pop('predictions')
        inp = json.loads((ROOT/'brusca/entradas'/(r['key']+'.json')).read_text())
        visits = observations(prior_seq('brusca',r),inp)
        h.append(dict(r=r,original=p['44']['value'],views=visits))
    return h


def ranker(data):
    # Contrastes dentro de la misma mano, cámara, visita y luz. No se usan el
    # reposo, la duración ni la condición de la otra toma durante la inferencia.
    pairs = defaultdict(dict)
    for a in data:
        r = a['r']
        if r['group']=='control':
            continue
        for v in a['views']:
            if v['t']>=5. and r['start']+r['stop']+1.<=v['at']:
                if r['T'] and v['at']<r['start']+r['T']+1.:
                    continue
                pairs[(r['seed'],v['at'])][r['group']] = np.asarray(contrast(v))
    arr = []
    for g in pairs.values():
        if 'parcial' in g:
            for k in ('frontera','supera','normal','retoma'):
                if k in g:
                    arr.append((g[k],g['parcial'],3. if k in ('frontera','supera') else 1.))
    a,b,w = map(np.array,zip(*arr))
    mu = np.median(np.vstack([a,b]),0)
    sd = np.maximum(.001,np.std(np.vstack([a,b]),0))
    x = ((a-mu)/sd).clip(-3.,3.)-((b-mu)/sd).clip(-3.,3.)
    fit = LogisticRegression(C=.005,fit_intercept=False,max_iter=400)
    fit.fit(np.vstack([x,-x]),np.repeat([1,0],len(x)),sample_weight=np.tile(w,2))
    pos = ((a-mu)/sd).clip(-3.,3.)@fit.coef_[0]
    neg = ((b-mu)/sd).clip(-3.,3.)@fit.coef_[0]
    border = np.median((pos+neg)/2)
    return dict(center=mu,width=sd,projection=fit.coef_[0],margin=border,n=len(x))


def train(data,variant='optica'):
    x,y,w = [],[],[]
    for a in data:
        r = a['r']
        if not r['T']:
            continue
        for v in a['views']:
            if v['at']<r['T']+r['start'] or v['t']<5.:
                continue
            sample = evidence(v,a['views'])
            if variant=='tiempo':
                sample = sample[:2]
            if variant=='color':
                sample = sample[2:]
            x.append(sample)
            y.append(r['T']-v['t'])
            w.append(1./max(4,len(a['views']))**.5)
    forest = ExtraTreesRegressor(n_estimators=160,max_depth=10,min_samples_leaf=7,
                    max_features=.5,n_jobs=2,random_state=45113)
    forest.fit(x,np.clip(y,-6.,10.),sample_weight=w)
    trees = [e.tree_ for e in forest.estimators_]
    n = max(t.node_count for t in trees)
    def pad(v):
        return np.pad(v,(0,n-len(v)))
    def branch(k,t):
        return pad(np.where(k<0,np.arange(t.node_count),k))
    model = dict(feat=np.stack([pad(np.maximum(t.feature,0)) for t in trees]),
             threshold=np.stack([pad(t.threshold) for t in trees]),
             left=np.stack([branch(t.children_left,t) for t in trees]),
             right=np.stack([branch(t.children_right,t) for t in trees]),
             values=np.stack([pad(t.value[:,0,0]) for t in trees]),factor=1.)
    assert np.allclose([regress(z,model).mean() for z in x[:100]],forest.predict(x[:100]))
    model.update(ranker(data))
    return model


if __name__=='__main__':
    if (ROOT/'pausa.npz').exists():
        raise FileExistsError('Variante B fijada')
    data = dataset()
    save(ROOT/'desarrolloB.json',data)
    print('datos',len(data),flush=True)
    for k in ('optica','tiempo','color'):
        m = train(data,k)
        print(k,m['n'],m['margin'],flush=True)
        np.savez(ROOT/('modeloB_'+k+'.npz'),**m)
