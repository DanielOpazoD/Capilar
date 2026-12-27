"""Réplica independiente para la pregunta difícil. Solo detenciones en 88, 89, 90 y 91 %."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from unittest.mock import patch
import json
import os
import time
import numpy as np
import torch
from banco45 import BANK,ROOT,Pair,design,save,save_track,load_track,read,cached,initial_frame,decode
from entradas45 import convert,extract,seal
from comprobar40 import frame_scan


NAME = 'umbral'
IDS = range(1453001,1453097)
BASE = ROOT/NAME


def create(seed):
    torch.set_num_threads(1)
    if not (BASE/'manos'/f'{seed}.json').exists():
        name = 'gradual' if seed%2 else 'brusca'
        with patch.dict(BANK,{name:IDS}):
            rows = [r for r in design(name,seed) if r['group'] in ('parcial','frontera')]
        scene = Pair(rows[0])
        save(BASE/'manos'/f'{seed}.json',[scene.render(r,BASE/'clips') for r in rows])
    pair = json.loads((BASE/'manos'/f'{seed}.json').read_text())
    files = [BASE/'clips'/(r['key']+'.mp4') for r in pair]
    end = pair[0]['start']+min(r['split'] for r in pair)
    count = frame_scan(files,end,pair[0]['fps'])
    for path,r in zip(files,pair,strict=True):
        key = r['key']
        dest = BASE/'entradas'/(key+'.json')
        if dest.exists():
            continue
        assert sha256(path.read_bytes()).hexdigest()==r['sha256']
        t,im,raw = decode(path)
        assert len(t)==40*r['fps']
        rest = initial_frame(path)
        z = read(t,im,raw,rest)
        seq = cached(t,im,raw,rest)
        save_track(BASE/'estable'/(key+'.npz'),z)
        save(BASE/'lectores'/(key+'.json'),seq)
        save(dest,extract(convert(seq),z,t[-1]))
    return dict(seed=seed,a=pair[0]['key'],b=pair[1]['key'],end=end,frames=count)


if __name__=='__main__':
    for sub in ('entradas','manos','estable','lectores','clips'):
        (BASE/sub).mkdir(exist_ok=True,parents=True)
    lock = BASE/'sellos.json'
    if not lock.exists():
        save(lock,seal())
    assert json.loads(lock.read_text())==seal()
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.environ.get('NCPU','9'))) as pool:
        items = []
        for j,p in enumerate(pool.map(create,IDS),1):
            items.append(p)
            if j%8==0:
                print(j,round(time.monotonic()-start,1),flush=True)
    save(BASE/'pixeles.json',items)
