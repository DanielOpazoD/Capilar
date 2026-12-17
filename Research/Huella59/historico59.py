"""Reconstruir la decisión previa por video. No usar ajustes entrenados con la misma mano."""
from concurrent.futures import ProcessPoolExecutor
import json,sys,os
import numpy as np
from banco59 import ROOT,pool_init,save,files
from banco58 import ROOT as LAST
from examen58 import EXAMS as A,results as before,sealed as a_tag
from examen58b import EXAMS as B,ROOT as EXT,results as newer,sealed as b_tag
from ajustar58 import development
from candidato58b import decide
from banco45 import load_track
from muestras58 import extract

def packet(r):
    v,l,x = r.get('obs56'),r.get('obs57'),r.get('x')
    m = r['reader']
    e,d = decide(m,v,l,x)
    return dict(key=r['key'],reader=m,obs56=v,obs57=l,x=x,event=e,diag=d,
        **{k:r[k] for k in ('seed','T','start','bank','variant','spec')})

def prior():
    with np.load(LAST/'pliegues.npz') as f:
        offsets = dict(zip(f['keys'],np.load(LAST/'cruce.npy').tolist(),strict=True))
    s = {k:[] for k in ('55','56','57')}
    for r in development():
        if r.get('x'):
            r['x']['local'] = offsets[r['key']]
        if r['reader']['m']:
            s[str(r['seed']//10000-101)].append(packet(r))
    for k,rows in s.items():
        with np.load(LAST/f'visitas-{k}.npz') as z:
            keys = z['keys'].tolist()
        by = {p['key']:p for p in rows}
        chosen = [by[q] for q in keys if q in by]
        assert len(chosen)==len(keys), (k,len(chosen),len(keys))
        save(ROOT/f'historia-{k}.json',chosen)
        print(k,len(chosen),sum(bool(r['event']) for r in chosen),flush=True)

def item(args):
    path,e = args
    return extract(load_track(path),e)

def last():
    h1,h2 = a_tag(),b_tag()
    rows = []
    with ProcessPoolExecutor(int(os.getenv('NCPU','3')),initializer=pool_init) as pool:
        arr = []
        for root,name,get,h in [(LAST,A,before,h1),(EXT,B,newer,h2)]:
            for k in name:
                records = [packet(r) for r in get(k,h) if r['reader']['m']]
                tasks = [(files(root/k,r)[1],r['event']) for r in records]
                for r,f in zip(records,pool.map(item,tasks,chunksize=9),strict=True):
                    if f:
                        arr.append(f)
                        rows.append(r)
        a,b,r,u = map(np.stack,zip(*arr))
    assert max(row['seed'] for row in rows)<1600001
    save(ROOT/'historia-58.json',rows)
    np.savez(ROOT/'visitas-58.npz',a=a,b=b,r=r,u=u,keys=[q['key'] for q in rows])
    print(58,len(rows),sum(bool(r['event']) for r in rows),flush=True)

def read(k):
    return json.loads((ROOT/f'historia-{k}.json').read_text())

def observations(k):
    with np.load((ROOT if k=='58' else LAST)/f'visitas-{k}.npz') as x:
        return {v:x[v] for v in ('a','b','r','u','keys')}

if __name__=='__main__':
    pool_init()
    if 'ultimo' not in sys.argv:
        prior()
    if 'previos' not in sys.argv:
        last()
