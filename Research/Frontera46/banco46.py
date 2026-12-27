"""Dos videos independientes por mano. El lector ignora las etiquetas del generador."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
import json
import os
import time
import sys
import numpy as np
import torch
from scipy.optimize import brentq
from banco45 import BANK,Pair,design,baseline,curve,save,save_track,read,cached,initial_frame,decode
from entradas45 import convert,extract,seal
from comprobar40 import frame_scan

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]/'build/r46'
OUT = HERE.parents[2]/'outputs/Capilar-46'
SERIES = dict(limite=range(1461001,1461193),general=range(1462001,1462097))


def trials(name,seed):
    ids = SERIES[name]
    j = int(np.random.default_rng(ids.start+467).permutation(len(ids))[seed-ids.start])
    with patch.dict(BANK,gradual=ids,brusca=ids):
        template = list(design('gradual' if j%2 else 'brusca',seed))[0]
    r = template
    # Ritmos, ángulos, guante, operador, luz y ruido idénticos dentro de la pareja.
    t,h = r['duration'],r['ramp']
    if name=='general' and (j//4)%3==0:
        t = float(np.random.default_rng([seed,469]).uniform(1.2,9.8))
        r.update(duration=t,ramp=0.)
        h = 0.
    kinds = ['parcial','frontera'] if name=='limite' else ['normal','retoma' if (j//2)%2 else 'control']
    for kind in kinds:
        level = .10 if kind=='frontera' else .11
        s = t if level==.10 else float(brentq(lambda x:float(baseline(x,r))-level,0.,t))
        delay = (2.,4.,6.)[(j//4)%3]
        item = dict(r,group=kind,level=level,stop=s,delay=delay,split=s-h,resume=s+delay-h,
                    key=sha256(f'46-{seed}-{kind}'.encode()).hexdigest()[:24])
        target = dict(normal=t,frontera=t+h,retoma=t+delay).get(kind)
        if kind=='retoma' and t<s+h:
            target = float(brentq(lambda x:float(curve(x,item))-.10,s+delay-h,s+delay+h))
        item['T'] = target
        if target:
            assert abs(curve(target,item)-.1)<1.e-7 and curve(target-.01,item)>.1
        elif kind=='parcial':
            assert curve(39.,item)>.10
        yield item


def records(name):
    for seed in SERIES[name]:
        yield from json.loads((ROOT/name/'manos'/f'{seed}.json').read_text())


def make(job):
    torch.set_num_threads(1)
    name,seed = job
    base = ROOT/name
    path = base/'manos'/f'{seed}.json'
    if not path.exists():
        spec = list(trials(name,seed))
        scene = Pair(spec[0])
        save(path,[scene.render(r,base/'clips') for r in spec])
    rows = json.loads(path.read_text())
    files = [base/'clips'/(r['key']+'.mp4') for r in rows]
    end = rows[0]['start']+min(r['split'] for r in rows)
    n = frame_scan(files,end,rows[0]['fps']) if name=='limite' else 0
    for r,file in zip(rows,files,strict=True):
        k = r['key']
        dest = base/'entradas'/(k+'.json')
        assert sha256(file.read_bytes()).hexdigest()==r['sha256']
        if dest.exists():
            continue
        t,im,raw = decode(file)
        assert len(t)==40*r['fps']
        rest = initial_frame(file)
        z = read(t,im,raw,rest)
        seq = cached(t,im,raw,rest)
        save_track(base/'estable'/(k+'.npz'),z)
        save(base/'lectores'/(k+'.json'),seq)
        save(dest,extract(convert(seq),z,t[-1]))
    return dict(seed=seed,a=rows[0]['key'],b=rows[1]['key'],end=end,frames=n)


if __name__=='__main__':
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','13'))) as pool:
        for name in sys.argv[1:] or SERIES:
            folder = ROOT/name
            for k in ('manos','clips','estable','lectores','entradas'):
                (folder/k).mkdir(parents=True,exist_ok=True)
            lock = folder/'sellos.json'
            stamp = dict(prior=seal(),generator=sha256(Path(__file__).read_bytes()).hexdigest())
            if not lock.exists():
                save(lock,stamp)
            assert json.loads(lock.read_text())==stamp
            out = []
            for i,p in enumerate(pool.map(make,((name,s) for s in SERIES[name])),1):
                out.append(p)
                if i%12==0:
                    print(name,i,round(time.monotonic()-start,1),flush=True)
            save(folder/'pixeles.json',out)
