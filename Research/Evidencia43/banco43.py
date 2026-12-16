"""Escenas donde sólo se detiene el cambio del tejido. La cámara sigue su trayectoria completa."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
import time
from unittest.mock import patch
import numpy as np
from scipy.optimize import brentq
import torch
from banco40 import SETS,Movie,specs,curve as prior
from observar39 import save
from analizarS41 import decode,initial_frame,stream,link,observation,add_profiles
from observar38 import observe,AXIS
from red40 import infer as phase
from red41 import infer as optical

ROOT = Path(__file__).resolve().parents[2]/'build/r43'
BANKS = {'escuela':range(1430001,1430145),'examen':range(1431001,1431181)}


def baseline(t,s):
    if not s['alt']:
        return prior(t,dict(s,T=s['duration']))
    z = np.maximum(0.,np.asarray(t))/s['duration']
    return (1.+(10.**.4-1.)*z**s['power'])**(-2.5)


def curve(t,s):
    u = np.asarray(t)
    if s['group']=='control':
        return np.zeros_like(u,dtype=float)
    if s['group'] in ('parcial','supera'):
        u = np.minimum(u,s['stop'])
    if s['group']=='retoma':
        u = u-np.clip(u-s['stop'],0.,s['delay'])
    return baseline(u,s)


class Scene(Movie):
    def profile(self,t,r):
        return curve(t,r)


def cases(name,seed):
    ids = BANKS[name]
    i = seed-ids.start
    j = int(np.random.default_rng(ids.start+43).permutation(len(ids))[i])
    rng = np.random.default_rng([438281,seed])
    train = name=='escuela'
    with patch.dict(SETS,examen=ids):
        r = next(specs('examen',seed))
    # Los estratos no se asignan por el módulo de la semilla de cámara.
    if train:
        t = float(rng.uniform(1.5,24.))
        r.update(width=108,fps=20)
    elif j<60:
        band = j//12
        t = float(rng.uniform(1. if band==0 else 2.*band,2.*band+2.))
    elif j<156:
        t = float(rng.uniform(10.,18.))
    else:
        t = float(rng.uniform(18.,24.))
    r.update(common=False,rest=None,duration=t,alt=bool(j%4==2 and not train),
             power=float(rng.uniform(.9,1.8)),noise=430000000+seed)
    fraction = (float(rng.uniform(.105,.33)) if train else (.11,.12,.15,.20,.30)[j%5])
    stop = brentq(lambda u:float(baseline(u,r))-fraction,0.,t)
    delay = float(rng.uniform(2.,8.)) if train else (2.,4.,6.)[(j//5)%3]
    types = ['normal','parcial']
    if train:
        types += ['retoma' if i%2 else 'supera']
    else:
        types += ['retoma' if (j//15)%2 else 'control']
        if j%3==0:
            types += ['supera']
    for k in types:
        truth = {'normal':t,'parcial':None,'control':None,'retoma':t+delay,'supera':t}[k]
        key = sha256(f'43/{seed}/{k}'.encode()).hexdigest()[:24]
        s = dict(r,key=key,group=k,T=truth,stop=1.12*t if k=='supera' else stop,
                 delay=delay,level=fraction)
        if truth:
            assert abs(curve(truth,s)-.10)<1.e-6 and curve(truth-.01,s)>.1
        elif k=='parcial':
            assert curve(40.,s)>.10
        yield s


def records(name):
    for seed in BANKS[name]:
        yield from json.loads((ROOT/name/'manos'/f'{seed}.json').read_text())


def read_grid(top,r):
    p = top/'clips'/(r['key']+'.mp4')
    assert sha256(p.read_bytes()).hexdigest()==r['sha256']
    t,im,raw = decode(p)
    assert len(t)==r['fps']*40
    return p,t,im,raw


def encode(history,grids,rest):
    a,b = phase(grids),optical(grids)
    values = iter(zip(grids,a,strict=True))
    obs = []
    for row in history:
        if row['meta']['reason']:
            obs.append(dict(m=row['meta']))
        else:
            x,net = next(values)
            obs.append(observation(row,x,rest,net))
    assert next(values,None) is None
    return add_profiles(link(history,obs,b),grids)


def job(item):
    torch.set_num_threads(1)
    name,seed = item
    top = ROOT/name
    dest = top/'manos'/f'{seed}.json'
    if not dest.is_file():
        rows = list(cases(name,seed))
        scene = Scene(rows[0])
        save(dest,[scene.render(r,top/'clips') for r in rows])
    for r in json.loads(dest.read_text()):
        target = top/'mallas'/(r['key']+'.npz')
        if target.exists():
            continue
        p,t,im,raw = read_grid(top,r)
        if name=='escuela':
            # Una trayectoria larga y otra temprana para aprender, sin observaciones del examen.
            xy,deficit = [],[]
            for end in (40.,19.):
                n = np.searchsorted(t,end+1.e-7,side='right')
                m,x = observe(t[:n],im[:n],raw[:n])
                if x is None or abs(m['onset']-r['start'])>.18:
                    continue
                xy.append(x)
                deficit.append(curve(AXIS.astype(float)+m['onset']-r['start'],r))
            payload = dict(x=np.array(xy,dtype='f'),d=np.array(deficit,dtype='f'))
        else:
            rest = initial_frame(p)
            pairs = list(stream(t,im,raw,rest))
            grids = [x for row,x in pairs if x is not None]
            grids = np.stack(grids) if grids else np.empty((0,len(AXIS),265),'f')
            seq = encode([row for row,_ in pairs],grids,rest)
            payload = dict(x=grids,seq=json.dumps(seq,allow_nan=False))
        with target.with_suffix('.part').open('wb') as f:
            np.savez(f,**payload)
        target.with_suffix('.part').replace(target)


if __name__=='__main__':
    jobs = []
    for name in sys.argv[1:]:
        for folder in ('clips','manos','mallas'):
            (ROOT/name/folder).mkdir(exist_ok=True,parents=True)
        jobs.extend((name,i) for i in BANKS[name])
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.environ.get('NCPU','10'))) as pool:
        for i,_ in enumerate(pool.map(job,jobs),1):
            if i%6==0 or i==len(jobs):
                print(i,len(jobs),round(time.monotonic()-start,1),flush=True)
