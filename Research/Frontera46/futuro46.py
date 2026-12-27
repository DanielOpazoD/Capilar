"""Segunda réplica para comparar exclusivamente pronósticos. Solo antecedentes del video."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from unittest.mock import patch
import json,os,time
from scipy.optimize import brentq
import numpy as np
import torch
from banco46 import Pair,SERIES,trials,ROOT,curve,baseline,decode,read,initial_frame,save,save_track

SEEDS = range(1465001,1465193)
FUTURE = ROOT/'pronostico'

def design(seed):
    i = int(np.random.default_rng(466441).permutation(len(SEEDS))[seed-SEEDS.start])
    rng = np.random.default_rng([seed,465])
    with patch.dict(SERIES,limite=SEEDS):
        r = next(trials('limite',seed))
    low,high = [(2.,6.),(6.,10.),(10.,14.),(14.,18.),(18.,21.),(21.,24.)][i%6]
    d = float(rng.uniform(low,high))
    # Una película por mano. No se puede aprovechar el parentesco al pronosticar.
    c = i//6%8
    g = 'normal' if c<4 else ('retoma' if c<6 else ('control' if c==6 else 'parcial'))
    delay = float(rng.uniform(1.5,5.5))
    r.update(group=g,ramp=0.,duration=d,delay=delay,level=.11,noise=467000000+seed,
             key=sha256(f'forecast-46/{seed}'.encode()).hexdigest()[:24])
    stop = brentq(lambda t:float(baseline(t,r))-.11,0.,d)
    r.update(stop=stop,split=stop,resume=stop+delay,band=[low,high],
             T={'normal':d,'retoma':d+delay}.get(g),length=35.-r['start'])
    assert not r['T'] or (abs(curve(r['T'],r)-.10)<1.e-7 and r['T']<r['length'])
    return r

def job(seed):
    torch.set_num_threads(1)
    dest = FUTURE/f'{seed}.json'
    if dest.exists():
        return
    spec = design(seed)
    r = Pair(spec).render(spec,FUTURE/'clips')
    p = FUTURE/'clips'/(spec['key']+'.mp4')
    t,im,raw = decode(p)
    z = read(t,im,raw,initial_frame(p))
    save_track(FUTURE/(r['key']+'.npz'),z)
    save(dest,r)

if __name__=='__main__':
    (FUTURE/'clips').mkdir(parents=True,exist_ok=True)
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','8'))) as pool:
        for i,_ in enumerate(pool.map(job,SEEDS),1):
            if i%24==0:
                print(i,round(time.monotonic()-start,1),flush=True)
