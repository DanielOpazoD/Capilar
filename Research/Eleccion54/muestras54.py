"""Construcción de matrices auxiliares. Las recuperaciones verdaderas supervisan solo el entrenamiento."""
from concurrent.futures import ProcessPoolExecutor
import json,sys,os,time
import numpy as np
from banco45 import load_track
from banco54 import ROOT,BANK,EXAMS,verify,prev
from preparar54 import training,LAST,files,pool_init
from preparar52 import cases
from datos52 import retrieve
from observar53 import datasets
from campo54 import zones
from replica53 import FOLDER as REPLICA

def extract(item):
    folder,r,ats = item
    z = load_track(files(folder,r)[1])
    return np.stack([zones(z,at) for at in ats])

def origin(name):
    if name=='base':
        rows,b = retrieve('curso')
        paths = {r['key']:f for f,r in cases('curso')}
        return rows,paths,b
    rows = training(name)
    if name=='curso':
        paths = {r['key']:f for name in prev.BANK for f,r in datasets(name)}
        for r in rows:
            paths.setdefault(r['key'],REPLICA)
    elif name=='anteriores':
        paths = {r['key']:f for f,r in datasets('historia')}
    elif name=='piloto':
        paths = {r['key']:BANK[name][0] for r in rows}
    else:
        raise ValueError(name)
    return rows,paths,None

def goals(r,t):
    # Para las familias con una curva conocida, enseñar además la fracción pendiente.
    if r.get('variant') not in ('normal','base','camara','brillo','ambos','reanuda','parcial','activo','lento','frontera'):
        return np.zeros_like(t),0.
    if r.get('T') and abs(prev.old.cam.profile(r['T'],r)-.1)>1.e-5:
        return np.zeros_like(t),0.
    return prev.old.cam.profile(t,r),1.

def build(name,pool):
    rows,paths,b = origin(name)
    jobs,labels = [],[]
    for r in rows:
        m = r['reader']
        if b is not None:
            at = [b['at'][j] for j in m['ix']]
        else:
            at = [p['at'] for p in m['calls']]
        if not at:
            continue
        jobs.append((paths[r['key']],r,at))
        labels.extend([(r,a) for a in at])
    print(name,len(jobs),len(labels),flush=True)
    data = np.concatenate(list(pool.map(extract,jobs,chunksize=10)))
    if name=='base':
        assert np.allclose([a for r,a in labels],b['at'])
        target = np.array([r['T'] or 0 for r,a in labels])
        confirmed = np.array([bool(r['T'] and a>=r['T']+r['start']-1.e-7) for r,a in labels])
        seen,seeds = [],[]
        for j,(r,a) in enumerate(labels):
            t = data[j,:,0]+b['onset'][j]-r['start']
            seen.append(goals(r,t))
            seeds.append(r['seed'])
        debt,mask = zip(*seen)
        print('perfil',int(sum(mask)),len(set(seeds)),flush=True)
        np.savez(ROOT/f'campo-{name}.npz',image=data,y=target,ok=confirmed,debt=np.array(debt),
               use=np.array(mask),ids=seeds,dense=b['dense'])
    else:
        np.savez(ROOT/f'campo-{name}.npz',image=data,ids=[r['seed'] for r,a in labels])

if __name__=='__main__':
    verify()
    with ProcessPoolExecutor(int(os.getenv('NCPU','3')),initializer=pool_init) as pool:
        for k in sys.argv[1:]:
            build(k,pool)
