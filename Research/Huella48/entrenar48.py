"""Aprender por mano y exportar árboles exclusivamente numéricos."""
from hashlib import sha256
import json
import numpy as np
from sklearn.ensemble import ExtraTreesRegressor,ExtraTreesClassifier
from banco48 import ROOT,LEARN,DEV,records,save
from frentes48 import BANK
from apoyo48 import TRAIN
from motor48 import MODEL,DEPTH,VIEWS,forest,inference,features,reason

def direction(r):
    if r['radial']:
        return np.array([0.,0.,float(r['sign'])])
    return np.array([np.cos(r['angle']),np.sin(r['angle']),0.])*r['sign']

def fit(x,y,mask,mode,name,m):
    cls = mode=='guard'
    cls_type = ExtraTreesClassifier if cls else ExtraTreesRegressor
    n,leaf,f,seed = dict(time=(224,2,.42,48),guard=(320,1,.35,148),dir=(160,3,.42,4801))[mode]
    model = cls_type(n_estimators=n,min_samples_leaf=leaf,max_features=f,max_depth=DEPTH,
                     random_state=seed,n_jobs=6).fit(x[mask],y[mask])
    rows = []
    starts = []
    total = 0
    for tree in model.estimators_:
        t = tree.tree_
        val = t.value[:,:,0]
        if cls:
            val = (t.value[:,0,1]/t.value[:,0,:].sum(1))[:,None]
        ix = np.arange(t.node_count)
        a = t.feature<0
        starts.append(total)
        rows.append([t.feature.clip(0),t.threshold,np.where(a,ix,t.children_left)+total,
                     np.where(a,ix,t.children_right)+total,val])
        total += t.node_count
    for k,u,dt in zip('fclrv',zip(*rows,strict=True),'idiif',strict=True):
        m[name+k] = np.concatenate(u).astype(dt)
    m[name+'z'] = np.array(starts,dtype='i')
    sample = x[::14]
    ref = model.predict_proba(sample)[:,1,None] if cls else model.predict(sample).reshape(len(sample),-1)
    assert np.allclose(ref,forest(sample,m,name).mean(1),atol=2.e-5)

def source():
    datasets = []
    rows = []
    for key,series in (('previos',LEARN+DEV),('curso',(BANK['curso'],)),('apoyo',(TRAIN,))):
        with np.load(ROOT/(key+'.npz'),allow_pickle=False) as a:
            ds = dict(a)
        r = {v['key']:v for _,v in records(series)}
        rows.extend([r[k] for k in ds['keys']])
        datasets.append(ds)
    return {k:np.concatenate([u[k] for u in datasets]) for k in datasets[0]},rows

def train():
    a,rows = source()
    s = np.array([r['seed'] for r in rows])
    pri = np.array([bool(r['cuts']['10']['47']) for r in rows])
    vis = np.array([r.get('variant','') in ('directo','inverso') for r in rows])
    old = np.isin(s,[seed for _,ids in LEARN for seed in ids])
    dev = np.isin(s,[seed for _,ids in DEV for seed in ids])
    # Para reconocer un cruce, evitar la asociación entre clips de luz fija y etiqueta.
    train = old|((s>=1483001)&(s<=1483064)&~vis)|((s>=1486001)&(s<=1486192))
    cal = dev|(s>1486192)|((s>1483064)&(s<=1483096))
    assert not set(s[cal])&set(s[train])
    t = np.array([r['T'] or 0. for r in rows])
    yes = t>0
    # La orientación tiene etiquetas propias, y nunca decide si hubo un cruce.
    target = np.array([direction(r) if b else np.zeros(3) for r,b in zip(rows,vis,strict=True)])
    m = {}
    fit(a['orientation'],target,vis,'dir','dir',m)
    results = dict(training=int(train.sum()),hands=len(set(s[train])),orientation=int(vis.sum()))
    for v in VIEWS:
        x,g = features(a,v)
        fit(x,t,train&yes,'time',v+'t',m)
        fit(g,yes,train,'guard',v+'g',m)
        estimates,sd,p = inference(a,m,v)
        error = abs(estimates-t)
        accept = np.array([reason({k:a[k][i] for k in ('amp','has','observed')},e,u,h,v)=='aceptada'
                       for i,(e,u,h) in enumerate(zip(estimates,sd,p,strict=True))])
        results[v] = {}
        for name,q in [('anterior',dev),('espacio',cal&~dev&(s<1486000)),('suave',cal&(s>1486000)),('todos',cal)]:
            added = q&~pri&accept
            ok = added&yes
            stats = dict(n=int(q.sum()),add=int(sum(ok)),fp=int(sum(added&~yes)),
                hit=int(sum(ok&(error<.5))),mae=float(error[ok].mean()) if ok.any() else None)
            results[v][name] = stats
            print(v,name,stats,flush=True)
        subset = cal&~pri&accept&yes
        # Banda descriptiva. El conjunto se usó para decidir el diseño.
        m[v+'band'] = np.quantile(error[subset],.9,method='higher')
        results[v]['band'] = float(m[v+'band'])
        save(ROOT/(v+'-dev.json'),[dict(seed=int(s[i]),v=rows[i].get('variant'),t=t[i],e=float(estimates[i]),
             p=float(p[i]),sd=float(sd[i]),observed=a['observed'][i].tolist(),amp=a['amp'][i],take=bool(accept[i]))
              for i in np.where(cal&~pri&(p>.75))[0]])
    np.savez_compressed(MODEL,**m)
    results['sha256'] = sha256(MODEL.read_bytes()).hexdigest()
    save(ROOT/'ajuste.json',results)
    print(results['sha256'],flush=True)

if __name__=='__main__':
    train()
