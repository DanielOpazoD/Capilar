"""Nuevas manos con semilla independiente para evaluar el fechado, nunca para ajustarlo."""
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch
import os,time
import mapa47 as factor
import plazo47 as pause

SETS = [(factor.ROOT/'factor2',range(1477001,1477097)),(factor.ROOT/'pausa2',range(1478001,1478145))]

def work(job):
    i,seed = job
    folder,ids = SETS[i]
    if i==0:
        with patch.multiple(factor,MAP=folder,HANDS=ids):
            factor.run(seed)
    else:
        with patch.multiple(pause,WINDOW=folder,SEEDS=ids):
            pause.work(seed)

if __name__=='__main__':
    jobs = []
    start = time.monotonic()
    for i,(folder,ids) in enumerate(SETS):
        (folder/'clips').mkdir(exist_ok=True,parents=True)
        jobs.extend((i,seed) for seed in ids)
    with ProcessPoolExecutor(int(os.getenv('NCPU','11'))) as pool:
        for i,_ in enumerate(pool.map(work,jobs),1):
            if i%20==0:
                print(i,round(time.monotonic()-start,1),flush=True)
