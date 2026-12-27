"""Desafío pareado de pausas y cohorte ordinaria independiente. Ningún parámetro entra al lector."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
import json
import os
import time
import numpy as np
import torch
from banco40 import SETS,Movie,specs,curve as original
from observar39 import save
from analizarS41 import observations,decode,initial_frame

ROOT = Path(__file__).resolve().parents[2]/'build/r42'
HANDS = {'pausa':range(1420001,1420037),'normal':range(1421001,1421037)}


def curve(t,r):
    if r['type']=='control':
        return np.zeros_like(np.asarray(t),dtype=float)
    if r['type']=='normal':
        return original(t,r)
    u = np.maximum(np.asarray(t),0.)
    flat = r['floor'] + (1.-r['floor'])*np.maximum(1.-u/r['pause'],0.)**2
    if r['type']=='retoma':
        return flat*10.**(-np.maximum(0.,u-r['resume'])/r['tempo'])
    return flat


class Scene(Movie):
    def profile(self,t,r):
        return curve(t,r)


def cases(group,seed):
    hands = HANDS[group]
    i = seed-hands.start
    rng = np.random.default_rng([420163,seed])
    with patch.dict(SETS,examen=hands):
        r = next(specs('examen',seed))
    if group=='pausa':
        stop = (.11,.13,.16)[i%3]
        delay = (3.,7.,12.)[(i//3)%3]
        start = float(rng.uniform(5.4,10.))
        speed = float(rng.uniform(4.,8.))
        r.update(pause=start,resume=start+delay,tempo=speed,rest=None)
        for k in ('parcial','retoma','supera'):
            floor = .2-stop if k=='supera' else stop
            true = None
            if k=='retoma':
                true = r['resume']+speed*np.log10(stop/.10)
            elif k=='supera':
                true = start*(1.-np.sqrt((.10-floor)/(1.-floor)))
            yield dict(r,key=key(seed,k),type=k,floor=floor,T=true)
    else:
        # Tiempos distribuidos por estratos. La misma mano tiene un control sin blanqueamiento.
        if i%3==0:
            r.update(T=float(rng.uniform(2.,9.99)),common=False,rest=None)
        yield dict(r,key=key(seed,'normal'),type='normal')
        yield dict(r,key=key(seed,'control'),type='control',T=None,rest=None)


def key(seed,k):
    return sha256(f'42/{seed}/{k}'.encode()).hexdigest()[:24]


def path(r):
    return ROOT/'clips'/(r['key']+'.mp4')


def records():
    for ids in HANDS.values():
        for seed in ids:
            yield from json.loads((ROOT/'manos'/f'{seed}.json').read_text())


def job(item):
    torch.set_num_threads(1)
    name,seed = item
    file = ROOT/'manos'/f'{seed}.json'
    if not file.exists():
        rows = list(cases(name,seed))
        scene = Scene(rows[0])
        for r in rows:
            if r['T'] is not None:
                assert abs(float(curve(r['T'],r))-.1)<1.e-6
        save(file,[scene.render(r,ROOT/'clips') for r in rows])
    for r in json.loads(file.read_text()):
        target = ROOT/'observaciones'/(r['key']+'.json')
        if target.exists():
            continue
        clip = path(r)
        assert sha256(clip.read_bytes()).hexdigest()==r['sha256']
        t,im,precise = decode(clip)
        assert len(t)==40*r['fps']
        # Se almacenan solamente entradas del lector, sin resultados ni anotaciones de la escena.
        save(target,list(observations(t,im,precise,initial_frame(clip))))


if __name__=='__main__':
    for folder in ('manos','clips','observaciones'):
        (ROOT/folder).mkdir(parents=True,exist_ok=True)
    jobs = [(k,s) for k,ids in HANDS.items() for s in ids]
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','10'))) as pool:
        for j,_ in enumerate(pool.map(job,jobs),1):
            if j%3==0:
                print(j,len(jobs),round(time.monotonic()-start,1),flush=True)
