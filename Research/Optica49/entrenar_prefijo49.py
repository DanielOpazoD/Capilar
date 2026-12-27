import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import torch
from sklearn.ensemble import ExtraTreesRegressor
from banco45 import load_track
from motor48 import adjusted
from base49 import ROOT,records
from cache49 import BANKS
from prefijo49 import prefix,design,residual,optical
from luz49 import network
from aprender49 import data
from entrenar49 import saveforest
from reloj49 import DEPTH

def worker(pair):
    folder,r = pair
    raw = r['cuts']['10']['47']
    z = load_track(folder/(r['key']+'.npz'))
    v = prefix(z,raw)
    if v:
        e = adjusted(raw)
        return (*v,r['seed'],r['T']-e['t90'],r['spec'])

def extract(name):
    jobs = [(f,r) for f,r in records(BANKS[name]) if r['T'] and r['cuts']['10']['47']
             and r['cuts']['10']['47']['at']>=r['start']+r['T']-1.e-7]
    with ProcessPoolExecutor(3) as pool:
        records_ = [z for z in pool.map(worker,jobs,chunksize=12) if z is not None]
    raw,info,seeds,y,spec = [np.stack(h) for h in zip(*records_,strict=True)]
    x = np.concatenate([optical(u) for u in np.array_split(raw,1+len(raw)//80)])
    with np.load(ROOT/'luz.npz',allow_pickle=False) as src:
        p = dict(src)
    # El corrector se fija antes del ajuste del error residual.
    f = design(x,info,network(p),p)
    np.savez(ROOT/(name+'-prefijo.npz'),x=f,raw=design(x,info,None,None),seeds=seeds,y=y,spec=spec)
    print(name,len(jobs),len(f),flush=True)

def train(key,suffix):
    with np.load(ROOT/'ajuste-prefijo.npz',allow_pickle=False) as a:
        t = ExtraTreesRegressor(n_estimators=224,min_samples_leaf=6,max_depth=DEPTH,
                    max_features=.28,n_jobs=4,random_state=49025).fit(a[key],a['y'])
    m = saveforest(t,False,'h')
    np.savez_compressed(ROOT/('prefijo'+suffix+'.npz'),**m)
    for name in ('desarrollo','piloto'):
        with np.load(ROOT/(name+'-prefijo.npz'),allow_pickle=False) as u:
            x,y,spec = [u[k] for k in (key,'y','spec')]
        z,sd = residual(x,m)
        print(name,'n',len(z),'percentiles',np.round(np.percentile(sd,[10,50,90]),2))
        for cut in (0.,.35,.6,1.):
            new = (cut*z).clip(-.55,.55)
            err = abs(new-y)
            print(cut,round(err.mean(),3),sum(err<.5),[(round(err[spec==b].mean(),3),sum(err[spec==b]<.5)) for b in [False,True]])

if __name__=='__main__':
    torch.set_num_threads(1)
    for k in ('ajuste','desarrollo','piloto'):
        extract(k)
    train('x','')
    train('raw','-bruto')
