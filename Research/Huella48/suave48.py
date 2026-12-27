"""Examen adverso del final, con detención asintótica y cruce fuera de ventana."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
import os,time
import numpy as np
import frentes48 as sim
from banco47 import baseline
from banco48 import ROOT

STRESS = (ROOT/'suave',range(1485001,1485097))
original = sim.design

def curve(t,r):
    d = baseline(t,r)
    return r['floor']+(1.-r['floor'])*d

def design(name,seed):
    v = list(original(name,seed))
    r = v[2 if seed%2 else 0]
    rng = np.random.default_rng([seed,4871])
    late = float(rng.uniform(8.01,9.94))
    # El último caso sigue recuperándose a los 10 s, sin asignar un cruce observado.
    for k,t,a in [('continuo',r['duration'],0.),('suave89',r['duration'],.11),
               ('tardio',late,0.),('activo',float(rng.uniform(10.1,13.)),0.)]:
        ok = t<10. and not a
        w = dict(r,T=t if ok else None,group='normal' if ok else 'parcial',floor=a,
            level=a,duration=t,variant=k,key=sha256(f'48/suave/{seed}/{k}'.encode()).hexdigest()[:24])
        assert (abs(curve(t,w)-.1)<1.e-6) if ok else (curve(10.,w)>.10)
        yield w

def job(seed):
    with patch.dict(sim.BANK,suave=STRESS),patch.multiple(sim,design=design,curve=curve):
        sim.job(('suave',seed))

if __name__=='__main__':
    d,ids = STRESS
    (d/'clips').mkdir(parents=True,exist_ok=True)
    s = d/'sello'
    h = sha256(Path(__file__).read_bytes()+Path(sim.__file__).read_bytes()).hexdigest()
    if not s.exists():
        s.write_text(h)
    assert s.read_text()==h
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','8'))) as pool:
        for i,_ in enumerate(pool.map(job,ids),1):
            if i%8==0:
                print(i,round(time.monotonic()-start,1),flush=True)
