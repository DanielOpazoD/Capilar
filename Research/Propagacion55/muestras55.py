"""Observaciones a las horas exactas del lector previo. Uso idéntico en MP4 y por lotes."""
from banco55 import BANK,files,ROOT,save,pool_init
from banco45 import load_track
from registro55 import sample
from campo55 import encode
from red55 import predict
from previa55 import obtain
import numpy as np
import json,sys

def frames(job):
    path,ts = job
    z = load_track(path) if ts else None
    return [sample(z,t) for t in ts]

def forecast(ms,obs,names):
    ptr,orders = [],[]
    for m,row in zip(ms,obs,strict=True):
        assert len(row)==len(m['calls'])
        m['estimaciones'] = [None]*len(row)
        for i,b in enumerate(row):
            if b:
                ptr.append((m,i))
                orders.append(b)
    if not orders:
        return
    f = encode(*map(np.stack,zip(*orders)))
    result = {k:predict(f,k) for k in names}
    for j,(m,i) in enumerate(ptr):
        m['estimaciones'][i] = {k:a[j] for k,a in result.items()}

NAMES = ('espacio','temporal','onda','curva')

def populate(rows,k,pool,names=NAMES):
    if k=='desarrollo':
        x = np.load(ROOT/f'campo-{k}.npy')
        with np.load(ROOT/f'{k}.npz') as archive:
            labels = json.loads(str(archive['labels']))
        lookup = {r['key']:r['reader'] for r in rows}
        for m in lookup.values():
            m['estimaciones'] = [None]*len(m['calls'])
        for i in range(0,len(labels),128):
            parts = {k:predict(x[i:i+128],k) for k in names}
            for j,(_,key,t,idx,*_) in enumerate(labels[i:i+128]):
                if idx>=0:
                    m = lookup[key]
                    assert abs(t-m['calls'][idx]['at'])<1.e-6
                    m['estimaciones'][idx] = {k:v[j] for k,v in parts.items()}
        return
    folder = BANK[k][0]
    for i in range(0,len(rows),64):
        sub = rows[i:i+64]
        jobs = [(files(folder,r)[1],[p['at'] for p in r['reader']['calls']]) for r in sub]
        data = pool.map(frames,jobs) if pool else map(frames,jobs)
        forecast([r['reader'] for r in sub],data,names)

def dev(k):
    assert k in ('desarrollo','piloto','ensayo')
    path = ROOT/f'fase-{k}.json'
    if not path.exists():
        a = obtain(k)
        populate(a,k,None)
        save(path,a)
    return json.loads(path.read_text())

if __name__=='__main__':
    pool_init()
    for k in sys.argv[1:]:
        print(k,len(dev(k)),flush=True)
