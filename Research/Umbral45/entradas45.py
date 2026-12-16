"""Preparar únicamente señales de video y redes ya entrenadas. Sin puntuar el examen."""
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from hashlib import sha256
import json
import os
import time
import sys
import numpy as np
import torch
from banco45 import ROOT,BANK,load_track,save
from politica44 import config
from ventanas44 import windows,packet
from consistencia44 import gates
from evidencia45 import profiles,photo
from patron45 import augment
from descriptores45 import vectorize
from red45 import digests

prior = lru_cache(None)(config)


def convert(seq):
    for x in seq:
        if 'inc' in x:
            x['inc'] = np.asarray(x['inc'],dtype='f').reshape(-1,4)
    return seq


def prior_seq(name,r):
    return convert(json.loads((ROOT/name/'lectores'/(r['key']+'.json')).read_text()))


def extract(seq,z,end):
    p = photo(z)
    signals = profiles(p,end)
    augment(z,signals,p)
    m = z['m'] if z else None
    return dict(w=windows(packet(z),end),rest=gates(z,end),m=m,
             candidates=vectorize(seq,m,signals,prior()['prior']['prior']['beta']))


def seal():
    here = ROOT.parent.parent/'Research/Umbral45'
    return dict(weights=digests(),prior=prior()['weights'],
          sources={k:sha256((here/(k+'45.py')).read_bytes()).hexdigest()
                  for k in ('banco','entradas','optica','patron','descriptores','evidencia','red')})


def job(item):
    torch.set_num_threads(1)
    name,seed = item
    base = ROOT/name
    meta = base/'manos'/f'{seed}.json'
    start = time.monotonic()
    while not meta.is_file():
        if time.monotonic()-start>2200:
            raise TimeoutError(seed)
        time.sleep(3.)
    for r in json.loads(meta.read_text()):
        k = r['key']
        dest = base/'entradas'/(k+'.json')
        if dest.exists():
            continue
        while not (base/'lectores'/(k+'.json')).exists():
            if time.monotonic()-start>2200:
                raise TimeoutError(k)
            time.sleep(2.)
        seq = prior_seq(name,r)
        z = load_track(base/'estable'/(k+'.npz'))
        save(dest,extract(seq,z,40.-1./r['fps']))


if __name__=='__main__':
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','3'))) as pool:
        for name in (sys.argv[1:] or BANK):
            (ROOT/name/'entradas').mkdir(parents=True,exist_ok=True)
            file = ROOT/name/'sellos.json'
            if not file.exists():
                save(file,seal())
            assert seal()==json.loads(file.read_text())
            for i,_ in enumerate(pool.map(job,((name,s) for s in BANK[name])),1):
                if i%16==0:
                    print(name,i,round(time.monotonic()-start,1),flush=True)
