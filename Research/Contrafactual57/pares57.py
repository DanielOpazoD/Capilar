"""Parejas históricas. Una toma sin foco solo aporta un objetivo al entrenamiento."""
from collections import defaultdict
from functools import lru_cache
from concurrent.futures import ProcessPoolExecutor
import json,sys,os
import numpy as np
from banco57 import ROOT,verify,pool_init,files
from datos55 import videos,ROOT as HIST
from banco45 import load_track
from registro55 import sample
from objetivos56 import SETS

def family(r):
    if r.get('variant') in ('nulo','activo'):
        return None
    # Conservar posición de la compresión, cámara, trayectoria tisular y vecino.
    fam = r.get('variant')
    if fam in ('base','brillo','camara','ambos'):
        fam = 'normal'
    cols = ('seed','shift','T','start','fps','width','crf','auto','wave','direction',
            'delay54','shape54','tau54','duration','smooth','resume','stop','level','noise','profile')
    return fam,tuple(r.get(k) for k in cols)

@lru_cache(maxsize=16)
def cached(path):
    return load_track(path)

def clean(job):
    idx,path,onset,at = job
    z = cached(path)
    if not z:
        return
    # Conservar la misma ventana física inclusive cuando la luz alteró la fecha detectada.
    other = dict(z,m=dict(z['m'],onset=onset))
    pair = sample(other,at)
    if pair:
        return idx,pair[0]

def build(k,pool):
    with np.load(HIST/f'{k}.npz') as z:
        labels = json.loads(str(z['labels']))
    data = {r['key']:(path,r) for path,r,_ in videos(k)}
    dark = defaultdict(list)
    for path,r in data.values():
        assert r['seed']<1560001
        if not r.get('spec') and family(r):
            dark[family(r)].append((path,r))
    jobs = []
    for i,(seed,key,at,ix,dur,ok,restart,light,fam,offset,n) in enumerate(labels):
        _,r = data[key]
        alt = dark.get(family(r),[])
        if light and len(alt)==1:
            folder,q = alt[0]
            assert r['key']!=q['key'] and q['seed']==seed and q['T']==r['T'] and not q.get('sweep',0.)
            jobs.append((i,files(folder,q)[1],r['start']+offset,at))
    result = [s for s in pool.map(clean,jobs,chunksize=12) if s]
    ids = [i for i,a in result]
    keys = {labels[i][1] for i in ids}
    hands = {labels[i][0] for i in ids}
    print(k,len(labels),len(jobs),len(ids),len(keys),len(hands),flush=True)
    np.savez(ROOT/f'pares-{k}.npz',ids=np.asarray(ids,int),rgb=np.asarray([a for _,a in result]))

if __name__=='__main__':
    verify()
    with ProcessPoolExecutor(int(os.getenv('NCPU','2')),initializer=pool_init) as pool:
        for k in sys.argv[1:] or SETS:
            build(k,pool)
