"""Auditoría retrospectiva sobre los dos bancos simulados de la ronda anterior."""
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from hashlib import sha256
import os
import json
import time
import torch
import numpy as np
from banco40 import ROOT
from prefijos39 import ROOT as OLD
from politicaC39 import route
from bancoC39 import frames as last
from replica39 import frames as prior
from observar38 import decode,observe
from inferir37 import initial_frame
from inferir40 import observation
from observar39 import save
from evidencia39 import same

BANKS = ('replica','estres','ultima','retoC')


def source(name):
    return (last if name in BANKS[2:] else prior)(name)


def load(name,key):
    p = OLD/name
    if name in BANKS[2:]:
        row = json.loads((p/'lecturas'/(key+'.json')).read_text())
        return row['history'],row['cuts']
    ref = json.loads((p/'scores'/(key+'.json')).read_text())
    history = json.loads((p/'escalas'/(key+'.json')).read_text())
    return history or ref['history'],ref['cuts']


def proposals(history):
    prev = before = None
    for row in history:
        m = row['meta']
        if m['reason']:
            continue
        cur = dict(m,radius=m['radius_px'])
        aligns = same(prev,cur)
        v = row.get('extra')
        old = row['ref'].get('38c')
        label = route(before,v,old is not None) if v and aligns else None
        if aligns and (label or old is not None):
            yield row,label
        prev,before = cur,v


def extract(job):
    torch.set_num_threads(1)
    name,r = job
    k = r['key']
    file = ROOT/'historico'/name/(k+'.json')
    if file.exists():
        return
    hist,_ = load(name,k)
    items = list(proposals(hist))
    obs = []
    if items:
        path = OLD/name/'clips'/(k+'.mp4')
        assert sha256(path.read_bytes()).hexdigest()==r['sha256']
        t,im,precise = decode(path)
        rest = initial_frame(path)
        for row,label in items:
            tick = row['meta']['tick']
            n = np.searchsorted(t,tick+1.e-7,side='right')
            m,x = observe(t[:n],im[:n],precise[:n])
            assert dict(m,tick=tick)==row['meta']
            obs.append(observation(row,x,rest))
    save(file,obs)


if __name__=='__main__':
    jobs = []
    for name in BANKS:
        (ROOT/'historico'/name).mkdir(exist_ok=True,parents=True)
        jobs.extend((name,r) for r in source(name))
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','10'))) as pool:
        for i,_ in enumerate(pool.map(extract,jobs),1):
            if i%100==0 or i==len(jobs):
                print(i,len(jobs),round(time.monotonic()-start,1),flush=True)
