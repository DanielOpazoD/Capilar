"""Control exploratorio de atajos. Un modelo ve solo el muestreo y la trayectoria del registro."""
from concurrent.futures import ProcessPoolExecutor
import os
import numpy as np
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.metrics import roc_auc_score
from banco58 import old,HERE,ROOT,EXAMS,files,pool_init,save
from banco45 import load_track
from muestras56 import shot
from historico58 import history

def auxiliary(path):
    z = load_track(path)
    q = shot(z,None)
    if q:
        return q[0],q[2].ravel()

def prepare(rows,root,pool):
    tasks = [files(root/r['bank'],r)[1] for r in rows]
    aux,y = [],[]
    for q,r in zip(pool.map(auxiliary,tasks,chunksize=12),rows,strict=True):
        if q:
            at,v = q
            aux.append(v)
            y.append([r['seed'],r['T'] or 0.,int(bool(r['T'] and r['start']+r['T']<=at+1.e-7))])
    return np.stack(aux),np.array(y)

def train(pool):
    dest = ROOT/'control-fijo.npz'
    if not dest.exists():
        rows = []
        for k,src in [('55',old.old.ROOT),('56',old.prior.ROOT),('57',old.ROOT)]:
            data = prepare(history(k),src,pool)
            rows.append(data)
            print(k,len(data[0]),flush=True)
        x,y = map(np.concatenate,zip(*rows))
        np.savez(dest,x=x,y=y)
    with np.load(dest) as z:
        x,y = z['x'],z['y']
    assert y[:,0].max()<1590001
    def fit(a,b):
        return ExtraTreesRegressor(n_estimators=125,max_depth=10,min_samples_leaf=8,
            max_features=.17,random_state=58709,n_jobs=4).fit(a,b)
    ok = y[:,2].astype(bool)
    return dict(n=len(x),manos=len(np.unique(y[:,0])),centro=float(np.median(y[ok,1]))),fit(x,y[:,2]),fit(x[ok],y[ok,1])

def main():
    from examen58 import results,sealed
    from examen58b import results as other,sealed as key,ROOT as root,EXAMS as tests
    pool_init()
    with ProcessPoolExecutor(int(os.getenv('NCPU','6')),initializer=pool_init) as pool:
        meta,a,b = train(pool)
        def stats(x,y):
            q = y[:,2].astype(bool)
            ref = y[q,1]
            return dict(n=len(x),positivos=len(ref),auc=float(roc_auc_score(q,a.predict(x))) if len(set(q))==2 else None,
                mae=float(np.mean(abs(b.predict(x[q])-ref))) if len(ref) else None,
                constante=float(np.mean(abs(meta['centro']-ref))) if len(ref) else None)
        out = dict(entreno=meta)
        for name,reader,h,folder,keys in [('58',results,sealed(),ROOT,EXAMS),('58B',other,key(),root,tests)]:
            blocks = {k:prepare(reader(k,h),folder,pool) for k in keys}
            out[name] = {k:stats(*g) for k,g in blocks.items()}
            out[name]['todos'] = stats(*map(np.concatenate,zip(*blocks.values())))
            print(name,out[name]['todos'],flush=True)
    save(HERE/'datos/Control.json',out)

if __name__=='__main__':
    main()
