"""Primera parte de 45 para ajustar, otra parte para desarrollo, sin tocar 46."""
from hashlib import sha256
import json,os
import numpy as np
from sklearn.ensemble import ExtraTreesRegressor
from banco46 import ROOT,save
from preparar46 import BANKS,source,examples
from bosque46 import DEPTH,FILE,infer

def trainable(r):
    return r['bank']!='final' and (r['bank'] not in ('gradual','brusca') or (r['seed']%1000)>24)

def fit(arr,target,mask,prefix):
    forest = ExtraTreesRegressor(n_estimators=192,min_samples_leaf=7,max_features=.28,
             max_depth=DEPTH,n_jobs=9,random_state=4601 if prefix=='t' else 4602)
    forest.fit(arr[mask],target[mask])
    start = []
    total = 0
    rows = []
    for est in forest.estimators_:
        tree = est.tree_
        idx = np.arange(tree.node_count)
        leaf = tree.feature<0
        start.append(total)
        rows.append((tree.feature.clip(0),tree.threshold,np.where(leaf,idx,tree.children_left)+total,
                     np.where(leaf,idx,tree.children_right)+total,tree.value[:,:,0]))
        total += len(idx)
    out = {prefix+k:np.concatenate(a).astype(dt) for k,a,dt in
           zip('fclrv',zip(*rows,strict=True),('i','d','i','i','f'),strict=True)}
    out[prefix+'s'] = np.asarray(start,dtype='i')
    return out,forest

def run():
    data = []
    for bank in BANKS:
        with np.load(ROOT/(bank+'.npz'),allow_pickle=False) as d:
            data.append(dict(d))
    x,v,y,k,t = [np.concatenate([z[name] for z in data]) for name in ('x','v','y','k','t')]
    cases = {r['key']:dict(r,bank=b) for r,b in examples()}
    train = np.array([trainable(cases[key]) for key in k])
    valid,dt,reached,deficit,pause = y.T
    clock = np.column_stack((dt.clip(-6,18),4*(dt>=0),4*((dt>0)&(dt<5)),4*pause))
    target = np.column_stack((100*(deficit-.10).clip(-.075,.055),3*reached))
    a,f = fit(x,clock,train&(valid>0),'t')
    b,g = fit(v,target,train,'g')
    model = dict(**a,**b)
    idx = ~train
    vals = infer(x[idx],v[idx],model)
    assert np.allclose(f.predict(x[idx]),vals[:,:4],atol=2.e-5)
    assert np.allclose(g.predict(v[idx]),vals[:,5:7],atol=2.e-5)
    np.savez_compressed(FILE,**model)
    result = {}
    for name,at,u in zip(k[idx],t[idx],vals,strict=True):
        result.setdefault(str(name),{})[str(at)] = u.tolist()
    dev = []
    for key,r in cases.items():
        if not trainable(r):
            row,_,_ = source(key)
            obs = result.get(key,{})
            row['vis'] = [(v,obs[str(v['at'])]) for v in row.pop('views') if str(v['at']) in obs]
            dev.append(row)
    save(ROOT/'dev.json',dev)
    print('manos',len(set(cases[p]['seed'] for p in k[train])),train.sum(),len(dev))
    print(sha256(FILE.read_bytes()).hexdigest())

if __name__=='__main__':
    run()
