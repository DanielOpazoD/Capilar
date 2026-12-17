"""Prueba adicional propuesta por Fable. Modificar solo el reloj del tejido."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
import os,time
import numpy as np
import frentes48 as sim
from banco48 import ROOT
from banco47 import curve as abrupt
from suave48 import original,curve as smooth
from scipy.optimize import brentq

CHALLENGE = (ROOT/'contraste',range(1487001,1487601))

def curve(t,r):
    return abrupt(t,r) if r['variant']=='plana89' else smooth(t,r)

def design(name,seed):
    # La plantilla base reparte sus intervalos originales en bloques de 48.
    # Un generador independiente asigna la duración al hacer la intervención.
    rng = np.random.default_rng([seed,4898])
    v = list(original(name,seed))
    row = v[2 if rng.random()<.5 else 0]
    duration = float(rng.uniform(1.4,7.75))
    stop = float(brentq(lambda t:smooth(t,dict(row,duration=duration,floor=0.))-.11,0.,duration))
    neg = 'plana89' if seed%2 else 'suave89'
    for k,a in [('antes',.8),('despues',1.25),(neg,1.)]:
        pos = k!=neg
        r = dict(row,duration=duration*a,T=duration*a if pos else None,group='normal' if pos else 'parcial',
           variant=k,floor=0. if pos else .11,level=.11,stop=stop,
           key=sha256(f'48/contraste/{seed}/{k}'.encode()).hexdigest()[:24])
        assert abs(curve(r['T'],r)-.1)<1.e-6 if pos else curve(10.,r)>.10
        yield r

def job(seed):
    with patch.dict(sim.BANK,contraste=CHALLENGE),patch.multiple(sim,design=design,curve=curve):
        sim.job(('contraste',seed))

if __name__=='__main__':
    d,ids = CHALLENGE
    (d/'clips').mkdir(parents=True,exist_ok=True)
    s = d/'sello'
    h = sha256(Path(__file__).read_bytes()+Path(sim.__file__).read_bytes()).hexdigest()
    if not s.exists():
        s.write_text(h)
    assert s.read_text()==h
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','10'))) as pool:
        for i,_ in enumerate(pool.map(job,ids),1):
            if i%25==0:
                print(i,round(time.monotonic()-start,1),flush=True)
