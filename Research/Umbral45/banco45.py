"""Pares del mismo pulpejo con divergencia tardía. Solo para simulación."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
import json
import os
import sys
import time
import numpy as np
import torch
from scipy.optimize import brentq
from banco44 import Independent,baseline,BANKS,cases,save
from banco43 import decode,initial_frame
from comparar44 import cached
from estable44 import read

ROOT = Path(__file__).resolve().parents[2]/'build/r45'
BANK = dict(brusca=range(1451001,1451097),gradual=range(1452001,1452097))


def warp(t,s,h):
    t = np.asarray(t,dtype=float)
    if h==0.:
        return np.minimum(t,s)
    # Integral de una velocidad que baja linealmente de 1 a 0.
    u = np.minimum(t,s+h)
    return np.where(t>=s+h,s,u-np.maximum(0.,u-s+h)**2/(4*h))


def curve(t,r):
    t = np.asarray(t)
    k,s,h = r['group'],r['stop'],r['ramp']
    if k=='control':
        return np.zeros_like(t,dtype=float)
    if k in ('parcial','frontera','retoma'):
        u = warp(t,s,h)
        v = np.where(t>=s+h,r['level'],baseline(u,r))
        if k=='retoma':
            u = 2*s-warp(2*s+r['delay']-t,s,h)
            v = np.where(t>s+r['delay']-h,baseline(u,r),v)
        return v
    return baseline(t,r)


class Pair(Independent):
    def profile(self,t,r):
        return curve(t,r)


def design(name,seed):
    ids = BANK[name]
    j = int(np.random.default_rng(ids.start+453).permutation(len(ids))[seed-ids.start])
    g = np.random.default_rng([45107,seed])
    with patch.dict(BANKS,examen=ids):
        r = next(cases('examen',seed))
    d = float(g.uniform(10.,24.))
    h = float(g.uniform(.45,1.35)) if name=='gradual' else 0.
    delay = (3.,4.5,6.)[(j//8)%3]
    r.update(alt=j%5==0,power=float(g.uniform(.88,1.85)),duration=d,delay=delay,
             light_seconds=float(g.uniform(1.4,9.2)),noise=450000000+seed,ramp=h)
    floor = (.11,.12)[j%2]
    for kind in ('normal','parcial','frontera','retoma' if j%8>=4 else 'control'):
        level = (.10,.09)[(j//2)%2] if kind=='frontera' else floor
        s = float(brentq(lambda x:float(baseline(x,r))-level,0.,d*2.))
        item = dict(r,key=sha256(f'45/{seed}/{kind}'.encode()).hexdigest()[:24],
                    group=kind,stop=s,level=level,split=s-h,resume=s+delay-h)
        T = dict(normal=d,parcial=None,retoma=d+delay,control=None).get(kind)
        if kind=='frontera':
            T = s+h if level==.10 else float(brentq(lambda x:float(curve(x,item))-.10,0.,s+h))
        if kind=='retoma' and d<s+h:
            T = float(brentq(lambda x:float(curve(x,item))-.10,s+delay-h,s+delay+h))
        item['T'] = T
        if T:
            assert abs(curve(T,item)-.1)<1.e-7 and curve(T-.01,item)>.1
        elif kind=='parcial':
            assert curve(40.,item)>.10
        yield item


def save_track(path,z):
    data = dict(z,m=json.dumps(z['m'],allow_nan=False)) if z else {}
    with path.with_suffix('.part').open('wb') as f:
        np.savez(f,**data)
    path.with_suffix('.part').replace(path)


def load_track(path):
    with np.load(path,allow_pickle=False) as data:
        if 'm' in data:
            return dict(m=json.loads(str(data['m'])),**{k:data[k] for k in data.files if k!='m'})


def records(name):
    for seed in BANK[name]:
        yield from json.loads((ROOT/name/'manos'/f'{seed}.json').read_text())


def prepare(batch):
    torch.set_num_threads(1)
    name,seed = batch
    folder = ROOT/name
    meta = folder/'manos'/f'{seed}.json'
    if not meta.exists():
        rows = list(design(name,seed))
        scene = Pair(rows[0])
        save(meta,[scene.render(r,folder/'clips') for r in rows])
    for r in json.loads(meta.read_text()):
        key = r['key']
        path = folder/'clips'/(key+'.mp4')
        track = folder/'estable'/(key+'.npz')
        stored = folder/'lectores'/(key+'.json')
        if track.exists() and stored.exists():
            continue
        assert sha256(path.read_bytes()).hexdigest()==r['sha256']
        t,im,raw = decode(path)
        assert len(t)==40*r['fps']
        rest = initial_frame(path)
        save_track(track,read(t,im,raw,rest))
        save(stored,cached(t,im,raw,rest))


if __name__=='__main__':
    todo = []
    for name in (sys.argv[1:] or BANK):
        for k in ('clips','manos','estable','lectores'):
            (ROOT/name/k).mkdir(parents=True,exist_ok=True)
        todo.extend((name,seed) for seed in BANK[name])
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','12'))) as pool:
        for i,_ in enumerate(pool.map(prepare,todo),1):
            if i%8==0:
                print(i,len(todo),round(time.monotonic()-start,1),flush=True)
