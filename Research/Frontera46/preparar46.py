"""Extraer desarrollo por video. Ningún acceso al examen."""
from concurrent.futures import ProcessPoolExecutor
import json,os
import numpy as np
from banco45 import ROOT as OLD,load_track
from banco46 import ROOT
from politica45 import observations,config
from entradas45 import convert
from politica44 import timeline as prior
from consenso45 import event
from optica46 import signal,check_rest

BANKS = ('brusca','gradual','umbral','replica','final')
def read(folder,k):
    seq = convert(json.loads((folder/'lectores'/(k+'.json')).read_text()))
    inp = json.loads((folder/'entradas'/(k+'.json')).read_text())
    views = observations(seq,inp)
    base = list(prior(seq,inp['w'],inp['rest'],config()['previous']))
    old = base[-1]['event'] if base else None
    z = load_track(folder/'estable'/(k+'.npz'))
    return old,views,z

def job(row):
    r,name = row
    k = r['key']
    old,vs,z = read(OLD/name,k)
    e = event(old,vs,z)
    s = signal(z)
    f = check_rest(z,s)
    path = ROOT/'curso'/k
    if s:
        np.savez(path.with_suffix('.npz'),**{k:s[k] for k in ('at','t','p','stat')},
                 ref=f if f is not None else np.empty(0))
    dest = {k:r[k] for k in ('key','seed','group','T','start','stop','level','ramp')}
    dest.update(bank=name)
    path.with_suffix('.json').write_text(json.dumps(dict(r=dest,m=s['m'] if s else None,views=vs,e=e)))
    return int(s is not None),len(vs),int(bool(e))

def examples(names=BANKS):
    return [(r,b) for b in names for r in json.loads((OLD/b/'resultados.json').read_text())]

def source(key):
    path = ROOT/'curso'/key
    row = json.loads(path.with_suffix('.json').read_text())
    s = ref = None
    if row['m']:
        with np.load(path.with_suffix('.npz'),allow_pickle=False) as d:
            s = dict(d,m=row['m'])
            f = s.pop('ref')
            ref = f if f.size else None
    return row,s,ref

if __name__=='__main__':
    (ROOT/'curso').mkdir(exist_ok=True)
    with ProcessPoolExecutor(int(os.getenv('NCPU','6'))) as pool:
        for name in BANKS:
            out = list(pool.map(job,examples([name]),chunksize=12))
            print(name,len(out),np.sum(out,axis=0),flush=True)
