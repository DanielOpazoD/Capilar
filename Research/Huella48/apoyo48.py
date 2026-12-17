"""Apoyo exclusivo para entrenamiento. Variar reflejo y déficit residual independientemente."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
import os,time
import numpy as np
import frentes48 as sim
from banco48 import ROOT
from suave48 import original,curve

TRAIN = (ROOT/'apoyo',range(1486001,1486241))

def design(name,seed):
    rng = np.random.default_rng([seed,48691])
    v = list(original(name,seed))
    r = v[2 if rng.random()<.5 else 0]
    finish = float(rng.uniform(1.05,8.9))
    delayed = float(rng.uniform(10.1,15.))
    for k,t,a in [('uno',r['duration'],0.),('dos',finish,0.),
                  ('residual',r['duration'],float(rng.uniform(.103,.19))),('largo',delayed,0.)]:
        ok = t<10. and not a
        w = dict(r,T=t if ok else None,group='normal' if ok else 'parcial',floor=a,
            level=a,duration=t,variant=k,key=sha256(f'48/apoyo/{seed}/{k}'.encode()).hexdigest()[:24])
        assert (abs(curve(t,w)-.1)<1.e-6) if ok else (curve(10.,w)>.10)
        yield w

def job(seed):
    with patch.dict(sim.BANK,apoyo=TRAIN),patch.multiple(sim,design=design,curve=curve):
        sim.job(('apoyo',seed))

if __name__=='__main__':
    d,ids = TRAIN
    (d/'clips').mkdir(parents=True,exist_ok=True)
    s = d/'sello'
    h = sha256(Path(__file__).read_bytes()+Path(sim.__file__).read_bytes()).hexdigest()
    if not s.exists():
        s.write_text(h)
    assert s.read_text()==h
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','8'))) as pool:
        for i,_ in enumerate(pool.map(job,ids),1):
            if i%20==0:
                print(i,round(time.monotonic()-start,1),flush=True)
