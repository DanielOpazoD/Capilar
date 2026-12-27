"""Separación estricta por mano. Los objetivos de espera se construyen con pronósticos fuera de muestra."""
import json,os,sys
from hashlib import sha256
from collections import Counter
import numpy as np
from sklearn.ensemble import ExtraTreesRegressor
from banco53 import HERE,ROOT,verify,save,BANK
from confianza53 import NAMES,assess,anticipate,scores,extract
from observar53 import dataset
from entrenar49 import saveforest
from reloj49 import DEPTH,forest

def prepared(name):
    rows,b = dataset(name)
    d = extract([r['reader'] for r in rows],b)
    return rows,d

def target(rows,d):
    ids,weights,t,seen,restart,next_i = [],[],[],[],[],[]
    for row in rows:
        m = row['reader']
        y = row['T']
        for k,(j,p) in enumerate(zip(m['ix'],m['calls'],strict=True)):
            assert j==len(ids)
            dt = p['at']-row['start']
            ids.append(row['seed'])
            weights.append(1./np.sqrt(len(m['ix'])))
            t.append(y or 0.)
            seen.append(bool(y and dt>=y-1.e-7))
            restart.append(float(row['group']=='retoma' and dt>row['resume']))
            next_i.append(j+1 if k+1<len(m['ix']) else -1)
    valid = np.array(seen)
    y = np.array(t)
    err = abs(d['t']-y[:,None])
    utility = np.clip((.65-err)/.30,0.,1.)
    return dict(hands=np.array(ids),weight=np.array(weights),y=y,ok=valid,nxt=np.array(next_i),
         scores=np.c_[utility,err.clip(0.,2.5),restart],resid=(y-d['t'][:,0]).clip(-3.5,4.5))

def fit(x,y,weight,key,count,leaf,share):
    est = ExtraTreesRegressor(n_estimators=count,max_depth=DEPTH,min_samples_leaf=leaf,max_features=share,
                n_jobs=int(os.getenv('THREADS','4')),random_state=5300+ord(key))
    est.fit(x,y,sample_weight=weight)
    p = saveforest(est,False,key)
    if y.ndim==2:
        p[key+'v'] = np.vstack([t.tree_.value[:,:,0] for t in est.estimators_]).astype('f')
    assert np.allclose(forest(x[::41],p,key).mean(1),est.predict(x[::41]),atol=.00001)
    return p

def train_clocks(d,y,take,nt):
    confirm = y['ok']&take
    params = {}
    for key,x,label,ids,leaf,share in [
           ('q',d['x'],y['scores'],confirm,5,.29),
           ('r',d['x'],y['resid'],confirm,4,.32),
           ('a',d['v'],y['ok'].astype(float),take,3,.32)]:
        params.update(fit(x[ids],label[ids],y['weight'][ids],key,nt,leaf,share))
    return params

def train():
    verify()
    rows,d = prepared('historia')
    ids = {r['seed'] for r in rows}
    for _,hands in BANK.values():
        assert not ids.intersection(hands)
    y = target(rows,d)
    n = len(y['ok'])
    print('historia',len(ids),len(rows),n,'observado',y['ok'].sum(),flush=True)
    unique = np.unique(y['hands'])
    folds = np.random.default_rng(5311).permutation(len(unique))%5
    split = folds[np.searchsorted(unique,y['hands'])]
    oof = {}
    for k in range(5):
        keep = split!=k
        assert not set(y['hands'][keep])&set(y['hands'][~keep])
        data = {key:v[~keep] for key,v in d.items()}
        p = train_clocks(d,y,keep,96)
        for key,v in assess(data,p).items():
            if key not in oof:
                oof[key] = np.empty((n,*v.shape[1:]),dtype=v.dtype)
            oof[key][~keep]=v
        print('bloque',k,keep.sum(),flush=True)
    # Valor de observar hasta la siguiente visita. El futuro solo interviene en las etiquetas.
    err = abs(oof['value']-y['y'])
    earned = np.clip((.65-err)/.30,0.,1.)
    utility = np.where(y['ok'],earned-.4*err.clip(0.,2.5),-2.)
    j = y['nxt']
    have = j>=0
    change = utility[j]-utility
    win = ((err[j]<.50)&(err>=.50)&y['ok'][j])|(~y['ok']&y['ok'][j])
    # Estima la utilidad de esperar, la opción de rescate y la fiabilidad de la cifra actual.
    labels = np.c_[change,win,earned*y['ok']]
    f = anticipate(d,oof)
    params = train_clocks(d,y,np.ones(n,dtype=bool),240)
    params.update(fit(f[have],labels[have],y['weight'][have],'w',192,8,.23))
    print('espera',have.sum(),'éxitos',win[have].sum(),flush=True)
    path = ROOT/'confianza.npz'
    np.savez_compressed(path,**params)
    (HERE/'pesos.sha256').write_text(sha256(path.read_bytes()).hexdigest()+'  '+path.name+'\n')
    np.savez(ROOT/'particiones.npz',**oof,split=split,ok=y['ok'],target=y['y'],t=d['t'])
    save(ROOT/'aprendizaje.json',dict(hands=len(ids),videos=len(rows),maps=sum(bool(r['reader']['calls']) for r in rows),
         opportunities=n,observed=int(y['ok'].sum()),transitions=int(have.sum()),folds=5,by_fold=np.bincount(split).tolist()))

if __name__=='__main__':
    train()
