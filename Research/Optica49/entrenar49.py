"""Aprender tiempo y veto con la salida óptica de otras manos."""
import numpy as np
import torch,sys,time
from sklearn.ensemble import ExtraTreesRegressor,ExtraTreesClassifier
from aprender49 import data,fit
from luz49 import network,restore
from reloj49 import DEPTH,forest,summarize,channels,clock
from base49 import ROOT

def saveforest(model,cls,name):
    rows = []
    starts = []
    total = 0
    for tree in model.estimators_:
        t = tree.tree_
        val = t.value[:,0,0]
        if cls:
            val = t.value[:,0,1]/t.value[:,0,:].sum(1)
        ix = np.arange(t.node_count)
        a = t.feature<0
        starts.append(total)
        rows.append((t.feature.clip(0),t.threshold,np.where(a,ix,t.children_left)+total,
                    np.where(a,ix,t.children_right)+total,val))
        total += t.node_count
    result = {name+k:np.concatenate(u).astype(dt)
              for k,u,dt in zip('fclrv',zip(*rows,strict=True),'idiif',strict=True)}
    result[name+'z'] = np.array(starts,dtype='i')
    return result

def crossfit(d,rows):
    # Una mano completa, con todas sus variantes, queda fuera de su corrector.
    y = []
    ids = np.array([r['seed'] for r in rows])
    folds = np.random.default_rng(4971).permutation(len(np.unique(ids)))%4
    f = folds[np.searchsorted(np.unique(ids),ids)]
    out = np.zeros(d['x'].shape[:2],dtype='f')
    for k in range(4):
        a = f!=k
        assert not set(ids[a])&set(ids[~a])
        p = fit(d['x'][a],[r for i,r in enumerate(rows) if a[i]],seed=4950+k)
        out[~a] = restore(d['x'][~a],network(p),p)
        print('bloque',k,len(ids[~a]),flush=True)
    np.savez(ROOT/'cruzada.npz',y=out,keys=[r['key'] for r in rows])
    return out

def fit_clock(x,d,rows):
    target = np.array([r['T'] or 0. for r in rows])
    usable = d['has']&(target<9.75)
    y = target>0
    sel = y
    t = ExtraTreesRegressor(n_estimators=192,min_samples_leaf=3,max_features=.42,max_depth=DEPTH,
             n_jobs=4,random_state=4921).fit(x[sel],target[sel])
    g = np.c_[x,d['g']]
    p = ExtraTreesClassifier(n_estimators=320,min_samples_leaf=2,max_features=.28,max_depth=DEPTH,
             n_jobs=4,random_state=4922).fit(g[usable],y[usable])
    m = {**saveforest(t,False,'t'),**saveforest(p,True,'p')}
    ix = np.arange(0,len(x),41)
    assert np.allclose(t.predict(x[ix]),forest(x[ix],m,'t').mean(1),atol=.00001)
    assert np.allclose(p.predict_proba(g[ix])[:,1],forest(g[ix],m,'p').mean(1),atol=.00001)
    return m

def train():
    d,rows = data('ajuste')
    if '--reuse' in sys.argv:
        with np.load(ROOT/'cruzada.npz',allow_pickle=False) as u:
            assert list(u['keys'])==[r['key'] for r in rows]
            y = u['y']
    else:
        y = crossfit(d,rows)
    for corrected,name in [(True,'reloj'),(False,'bruto')]:
        x = summarize(d['x'],y,d['q']) if corrected else channels(d,None,None,False)[0]
        m = fit_clock(x,d,rows)
        np.savez_compressed(ROOT/(name+'.npz'),**m)
        print(name,'listo',flush=True)

if __name__=='__main__':
    torch.set_num_threads(1)
    train()
