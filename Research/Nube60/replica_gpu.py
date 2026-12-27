"""Segundo banco independiente, con tiempos entre los puntos de la rejilla."""
from concurrent.futures import ProcessPoolExecutor
import json
import os
import time
from unittest.mock import patch
import numpy as np
import independiente as pilot
import cruce
from banco60 import ROOT, pool_init
from elegido60 import tag

IDS = range(1698001,1698097)
FOLDER = ROOT/'cloud'/'replica'
SHAPE = cruce.shape


def run(task):
    seed, kind, goal = task
    flexible = seed >= IDS.start+48
    with patch.object(pilot,'SEEDS',IDS), patch.object(pilot,'OUT',FOLDER):
        with patch.dict(cruce.sim.prev.old.BANK,cruce=(FOLDER,IDS)):
            config = list(cruce.sim.series('cruce',seed))[2+seed%2]
        if flexible and goal:
            fps = config['fps']
            rng = np.random.default_rng([617,seed,goal])
            initial = goal
            goal = round((goal+rng.uniform(-.35,.35))*fps)/fps
            if goal==initial:
                goal += 1./fps
        def shape(hand,r,t):
            if flexible:
                r=dict(r,delay54=(.12,.52,.67)[seed%3])
            return SHAPE(hand,r,t)
        with patch.object(cruce,'shape',shape):
            result,arrays = pilot.example((seed,kind,goal))
        result.update(flexible=flexible,nominal=task[-1])
        return result,arrays


def main():
    FOLDER.mkdir(parents=True,exist_ok=True)
    tasks=[(i,k,t) for i in IDS for k in ('simple','doble','nulo','parcial')
           for t in (range(1,10) if k in ('simple','doble') else [None])]
    seal=tag()
    started=time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','12')),initializer=pool_init) as pool:
        pairs=[]
        for j,p in enumerate(pool.map(run,tasks)):
            pairs.append(p)
            if (j+1)%120==0:
                print(j+1,round(time.monotonic()-started,1),flush=True)
    assert len({r['sha'] for r,_ in pairs})==len(pairs)==1920 and seal==tag()
    indexes=[i for i,(_,d) in enumerate(pairs) if d]
    np.savez_compressed(FOLDER/'lecturas.npz',index=indexes,
                        **{k:np.stack([pairs[i][1][k] for i in indexes]) for k in ('a','f','base','limit')})
    (FOLDER/'registro.json').write_text(json.dumps(dict(rows=[r for r,_ in pairs],seal=seal)))


if __name__=='__main__':
    main()
