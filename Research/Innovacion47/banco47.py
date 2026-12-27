"""Cuatro destinos por mano, prefijo indistinguible entre pausa y detención."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
import json,os,time
import numpy as np
from scipy.optimize import brentq
import torch
from banco46 import BANK,Pair,design,curve,baseline,decode,initial_frame,read,cached,save_track
from banco46 import frame_scan,seal,extract,convert,save

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]/'build/r47'
OUT = HERE.parents[2]/'outputs/Capilar-47'
EXAM = ROOT/'examen'
SEEDS = range(1471001,1471193)
BANDS = ((2.,7.),(7.,12.),(12.,17.),(17.,23.))

def trials(seed):
    i = int(np.random.default_rng(474101).permutation(len(SEEDS))[seed-SEEDS.start])
    rng = np.random.default_rng([47002,seed])
    with patch.dict(BANK,brusca=SEEDS):
        r = next(design('brusca',seed))
    band = i%4
    tight = (i//4)%2==0
    t = float(rng.uniform(*BANDS[band]))
    h = float(min(t*.12,rng.uniform(.4,1.25))) if i//8%2 else 0.
    r.update(duration=t,ramp=h,band=band,alt=bool(rng.random()<.23),noise=470000000+seed)
    delay = float(rng.uniform(max(2*h+.25,1.7),6.0))
    limit = .11 if tight else float(rng.uniform(.12,.30))
    for kind in ('parcial','retoma','normal','frontera' if tight else 'control'):
        level = .10 if kind=='frontera' else limit
        s = t if kind=='frontera' else float(brentq(lambda x:float(baseline(x,r))-level,0.,t))
        item = dict(r,group=kind,stop=s,level=level,split=s-h,resume=s+delay-h,delay=delay,
                    key=sha256(f'47/{seed}/{kind}'.encode()).hexdigest()[:24])
        target = dict(normal=t,frontera=t+h,retoma=t+delay).get(kind)
        if kind=='retoma' and t<s+h:
            target = float(brentq(lambda x:float(curve(x,item))-.1,s+delay-h,s+delay+h))
        item['T'] = target
        if target:
            assert abs(curve(target,item)-.1)<1.e-7 and curve(target-.01,item)>.10
            assert item['start']+target+5.<40.
        if kind=='parcial':
            assert curve(39.,item)>.10
        yield item

def make(seed):
    torch.set_num_threads(1)
    path = EXAM/'manos'/f'{seed}.json'
    if not path.exists():
        spec = list(trials(seed))
        scene = Pair(spec[0])
        save(path,[scene.render(r,EXAM/'clips') for r in spec])
    items = json.loads(path.read_text())
    files = [EXAM/'clips'/(r['key']+'.mp4') for r in items]
    r = items[0]
    checks = []
    for a,b,t in [(0,1,r['resume']),(0,2,r['split'])]+([(0,3,r['split'])] if items[3]['group']=='frontera' else []):
        end = r['start']+t
        count = frame_scan([files[a],files[b]],end,r['fps'])
        checks.append(dict(first=items[a]['key'],second=items[b]['key'],end=end,n=count))
    for r,file in zip(items,files,strict=True):
        k = r['key']
        dest = EXAM/'entradas'/(k+'.json')
        assert sha256(file.read_bytes()).hexdigest()==r['sha256']
        if dest.exists():
            continue
        t,im,raw = decode(file)
        assert len(t)==40*r['fps']
        rest = initial_frame(file)
        z = read(t,im,raw,rest)
        seq = cached(t,im,raw,rest)
        save_track(EXAM/'estable'/(k+'.npz'),z)
        save(EXAM/'lectores'/(k+'.json'),seq)
        save(dest,extract(convert(seq),z,t[-1]))
    return checks

def records():
    for seed in SEEDS:
        yield from json.loads((EXAM/'manos'/f'{seed}.json').read_text())

if __name__=='__main__':
    for seed in SEEDS:
        assert len(list(trials(seed)))==4
    for k in ('manos','clips','estable','lectores','entradas'):
        (EXAM/k).mkdir(exist_ok=True,parents=True)
    lock = EXAM/'sellos.json'
    stamp = dict(prior=seal(),generator=sha256(Path(__file__).read_bytes()).hexdigest())
    if not lock.exists():
        save(lock,stamp)
    assert json.loads(lock.read_text())==stamp
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','12'))) as pool:
        out = []
        for i,p in enumerate(pool.map(make,SEEDS),1):
            out += p
            if i%8==0:
                print(i,round(time.monotonic()-start,1),flush=True)
    save(EXAM/'pixeles.json',out)
