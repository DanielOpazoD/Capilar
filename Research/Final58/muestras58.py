"""Una sola ventana. El reloj recibe solo el cambio posterior a la retirada estimada."""
from concurrent.futures import ProcessPoolExecutor
import sys,os
import numpy as np
from banco58 import ROOT,old,files,pool_init
from muestras56 import shot
from banco45 import load_track
from historico58 import history

def extract(z,e):
    item = shot(z,e)
    if not item:
        return
    at,rgb,aux = item
    m = z['m']
    pre = z.get('rest')
    if pre is None or z.get('rest_support',0.)<.38 or not np.isfinite(pre).all():
        pre = np.zeros((86,3),'f')
    quality = [m['onset'],at,z.get('rest_support',0.),m['radius'],m['confidence'],m['first']]
    return rgb,aux,pre[:86].astype('f'),np.array(quality,float)

def job(item):
    path,e = item
    return extract(load_track(path),e)

def gather(rows,pool,folder=None):
    collect = []
    for j in range(0,len(rows),192):
        items = rows[j:j+192]
        inputs = []
        for r in items:
            base = old.ROOT if r['seed']>=1580001 else old.prior.ROOT if r['seed']>=1570001 else old.old.ROOT
            path = files(folder or base/r['bank'],r)[1]
            inputs.append((path,r['predictions']['57']['value']))
        for i,q in enumerate(pool.map(job,inputs,chunksize=8)):
            if q:
                collect.append((j+i,*q))
    idx,a,b,r,u = map(np.stack,zip(*collect))
    return dict(idx=idx,a=a,b=b,r=r,u=u,keys=[rows[j]['key'] for j in idx])

def build(k,pool):
    rows = history(k)
    a = gather(rows,pool)
    np.savez(ROOT/f'visitas-{k}.npz',**a)
    print(k,len(rows),len(a['idx']),flush=True)

if __name__=='__main__':
    pool_init()
    with ProcessPoolExecutor(int(os.getenv('NCPU','2')),initializer=pool_init) as pool:
        for k in sys.argv[1:] or ('55','56','57'):
            build(k,pool)
