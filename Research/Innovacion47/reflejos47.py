"""Prueba adicional con reflejo tardío independiente de la trayectoria del pulpejo."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from unittest.mock import patch
from pathlib import Path
import os,time,json
import numpy as np
import torch
from banco47 import (ROOT,Pair,BANK,design,baseline,curve,brentq,save,decode,initial_frame,
                      read,cached,save_track,extract,convert,seal)

STRESS = ROOT/'reflejo'
IDS = range(1472001,1472097)

def cases(seed):
    rng = np.random.default_rng([47013,seed])
    i = int(np.random.default_rng(47048).permutation(len(IDS))[seed-IDS.start])
    with patch.dict(BANK,brusca=IDS):
        r = next(design('brusca',seed))
    a,b = [(1.5,5.),(5.,10.),(10.,16.),(16.,22.)][i%4]
    d = float(rng.uniform(a,b))
    level = float(rng.choice([.11,.13,.18,.24]))
    r.update(duration=d,ramp=0.,level=level,sweep=float(rng.uniform(.18,.44)),
             light_seconds=float(rng.uniform(1.25,4.8)),peak=float(rng.uniform(8.,23.)),
             tint=rng.uniform(.78,1.22,3).tolist(),crf=int(rng.choice([18,22,27])),
             alt=bool(rng.random()<.3),noise=478000000+seed,band=i%4)
    stop = float(brentq(lambda t:float(baseline(t,r))-level,0,d))
    delay = float(rng.uniform(2.,6.))
    for kind in ('normal' if i//4%2==0 else 'retoma','control' if i//8%2==0 else 'parcial'):
        T = dict(normal=d,retoma=d+delay).get(kind)
        v = dict(r,stop=stop,split=stop,resume=stop+delay,delay=delay,group=kind,T=T,
               key=sha256(f'47-luz-{seed}-{kind}'.encode()).hexdigest()[:24])
        assert not T or abs(curve(T,v)-.10)<1.e-7
        yield v

def job(seed):
    torch.set_num_threads(1)
    path = STRESS/'manos'/f'{seed}.json'
    if not path.exists():
        items = list(cases(seed))
        scene = Pair(items[0])
        save(path,[scene.render(r,STRESS/'clips') for r in items])
    for r in json.loads(path.read_text()):
        k = r['key']
        dest = STRESS/'entradas'/(k+'.json')
        movie = STRESS/'clips'/(k+'.mp4')
        assert sha256(movie.read_bytes()).hexdigest()==r['sha256']
        if dest.exists():
            continue
        t,im,raw = decode(movie)
        assert len(t)==40*r['fps']
        rest = initial_frame(movie)
        z = read(t,im,raw,rest)
        seq = cached(t,im,raw,rest)
        save_track(STRESS/'estable'/(k+'.npz'),z)
        save(STRESS/'lectores'/(k+'.json'),seq)
        save(dest,extract(convert(seq),z,t[-1]))

if __name__=='__main__':
    for name in ('manos','clips','estable','lectores','entradas'):
        (STRESS/name).mkdir(exist_ok=True,parents=True)
    lock = STRESS/'sellos.json'
    stamp = dict(prior=seal(),generator=sha256(Path(__file__).read_bytes()).hexdigest())
    if not lock.exists():
        save(lock,stamp)
    assert json.loads(lock.read_text())==stamp
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','9'))) as pool:
        for i,_ in enumerate(pool.map(job,IDS),1):
            if i%12==0:
                print(i,round(time.monotonic()-start,1),flush=True)
