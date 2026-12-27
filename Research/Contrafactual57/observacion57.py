"""Visitas físicas de Capilar 56 y lecturas pareadas de los relojes 57."""
from concurrent.futures import ProcessPoolExecutor
import os,sys,time,json
import numpy as np
from banco57 import ROOT,BANK,pool_init,prior,old,files,save
from muestras56 import previous,shot,extract
from candidato56 import previous as baseline,decide as old_decide,calibrate as old_bias
from tiempo57 import predict
from senal57 import views

def history(k):
    if k=='56':
        return [r for key in prior.BANK for r in json.loads((prior.ROOT/f'resultados-{key}.json').read_text())['rows']]
    assert k=='55'
    src = previous()
    observations = json.loads((prior.ROOT/'respaldo.json').read_text())
    # En 55 la calibración residual que se usó en 56 vio esas manos.
    # Reemplazarla por su predicción fuera del pliegue para toda visita válida.
    with np.load(prior.ROOT/'pliegues.npz') as p:
        honest = {key:v.tolist() for key,v in zip(p['keys'],p['oof'])}
    pack = []
    for r in src:
        m = r['reader']
        r['obs56'] = v = observations.get(r['key'])
        if v:
            pack.append((m,*baseline(m),v))
    old_bias(pack)
    from examenB45 import isolated
    for r in src:
        if r['key'] in honest:
            r['obs56']['bias'] = honest[r['key']]
        e,r['diag'] = old_decide(r['reader'],r['obs56'])
        r['predictions']['56'] = isolated(e,r)
    return src

def metrics(v):
    a,c,r = [v[k] for k in ('raw','clean','red')]
    def stats(x):
        s = x.mean(2)
        gain = s[:,:3].mean(1)-s[:,-3:].mean(1)
        mono = gain/(.15+abs(np.diff(s,axis=1)).sum(1))
        spread = (x[:,:3].mean(1)-x[:,-3:].mean(1))
        return [gain,mono,np.ptp(s,1),spread.std(1),(spread>2.).mean(1),
              s[:,-8:].std(1),s[:,3:9].mean(1)]
    delta = abs(c-a)
    return np.stack([v['glare'],v['energy'].max(1),v['energy'][:,-4:].mean(1),
            v['sd'].mean((1,2)),v['sd'].mean(2).max(1),delta.mean((1,2)),delta.mean(2).max(1),
            np.ptp(r.mean(2),1),*stats(c),*stats(a)],axis=1)

def analyze(seq):
    a,b = map(np.stack,zip(*seq))
    x,derived = views(a,b)
    return x[0],x[1],metrics(derived)

def predict_pair(a,b,q,ats):
    lists = [predict(x,name) for x,name in zip((a,b),('tejido','observado'))]
    return [dict(clean=c,raw=r,signal=u.tolist(),at=float(t)) for c,r,u,t in zip(*lists,q,ats,strict=True)]

def prepare(rows,pool,folder=None):
    for i in range(0,len(rows),96):
        part = rows[i:i+96]
        jobs = [(files(folder or ((old.ROOT if r['seed']<1570001 else prior.ROOT)/r['bank']),r)[1],
                    r['predictions']['56']['value']) for r in part]
        carry = [(i+j,*o) for j,o in enumerate(pool.map(extract,jobs,chunksize=8)) if o]
        if carry:
            idx,at,a,b = zip(*carry)
            yield np.array(idx),np.array(at),*analyze(zip(a,b))

def enrich(rows,folder,pool):
    for idx,ts,a,b,q in prepare(rows,pool,folder):
        for j,v in zip(idx,predict_pair(a,b,q,ts),strict=True):
            rows[j]['obs57'] = v

def build(k,pool):
    rows = history(k)
    parts = list(prepare(rows,pool))
    idx,at,a,b,q = [np.concatenate(cols) for cols in zip(*parts)]
    assert all(rows[i].get('obs56') and abs(rows[i]['obs56']['at']-t)<1.e-6 for i,t in zip(idx,at))
    np.savez(ROOT/f'visitas-{k}.npz',idx=idx,at=at,a=a,b=b,q=q,keys=[r['key'] for r in rows])
    print(k,len(rows),len(idx),flush=True)

def assign(k):
    with np.load(ROOT/f'visitas-{k}.npz') as p:
        idx,at,a,b,q,keys = [p[s] for s in ('idx','at','a','b','q','keys')]
    result = {}
    for i in range(0,len(at),128):
        sl = slice(i,i+128)
        result.update(zip(keys[idx[sl]],predict_pair(a[sl],b[sl],q[sl],at[sl]),strict=True))
    save(ROOT/f'lecturas-{k}.json',result)
    print(k,len(result),flush=True)

def prepared(k):
    rows = history(k)
    info = json.loads((ROOT/f'lecturas-{k}.json').read_text())
    for r in rows:
        r['obs57'] = info.get(r['key'])
    return rows

if __name__=='__main__':
    pool_init()
    keys = sys.argv[2:] or ['55','56']
    if sys.argv[1]=='datos':
        with ProcessPoolExecutor(2,initializer=pool_init) as pool:
            for k in keys:
                build(k,pool)
    else:
        for k in keys:
            assign(k)
