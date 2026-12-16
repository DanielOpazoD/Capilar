"""Última prueba de falsación. Banco del mismo simulador que 39B, con familias nuevas."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from unittest.mock import patch
import os
import json
import time
import numpy as np
import torch
from banco38 import Long,curve
from replica39 import GROUPS as PREVIOUS,specs
from prefijos39 import ROOT,TICKS
from analizarB39 import timeline
from observar38 import decode,observe
from inferir37 import initial_frame
from observar39 import save
from comparador39 import schedule,comparison

SETS = {'ultima':('replica',range(1170001,1170161)),'retoC':('estres',range(1180001,1180081))}


def new_group(name,seed):
    source,seeds = SETS[name]
    # Cambiar solo el rango de manos durante la generación y restaurar el banco B.
    with patch.dict(PREVIOUS,{source:seeds}):
        return list(specs(source,seed))


def frames(name):
    for i in SETS[name][1]:
        yield from json.loads((ROOT/name/f'{i}.json').read_text())


def worker(job):
    torch.set_num_threads(1)
    name,seed = job
    top = ROOT/name
    dest = top/f'{seed}.json'
    if not dest.exists():
        group = new_group(name,seed)
        scene = Long(group[0])
        save(dest,[scene.render(r,top/'clips') for r in group])
    for s in json.loads(dest.read_text()):
        file = top/'lecturas'/(s['key']+'.json')
        if file.exists():
            continue
        path = top/'clips'/(s['key']+'.mp4')
        assert sha256(path.read_bytes()).hexdigest()==s['sha256']
        if s['T']:
            assert abs(curve(s['T'],s)-.1)<1.e-6 and abs(curve(s['rest'],s)-.01)<1.e-6
        else:
            assert curve(40.,s)>.1 if s['kind']=='incompleto' else curve(0.,s)==0.
        t,im,precise = decode(path)
        assert len(t)==s['fps']*40 and np.max(abs(t-np.arange(len(t))/s['fps']))<.001
        ref = initial_frame(path)
        steps = list(timeline(t,im,precise,ref))
        dt = {a['meta']['tick']*s['fps']:a['ref'] for a in steps if a['meta']['tick'] in TICKS}
        assert len(dt)==len(TICKS)
        cuts = {}
        for label,i in schedule(s).items():
            if i>=len(t):
                cuts[label]=None
                continue
            reading = dt.get(i)
            if reading is None:
                reading = comparison(*observe(t[:i+1],im[:i+1],precise[:i+1]),ref)
            cuts[label]=dict(stop=float(t[i]),**reading)
        save(file,dict(history=steps,cuts=cuts))


if __name__=='__main__':
    jobs = []
    for name,(_,seeds) in SETS.items():
        for folder in ('clips','lecturas'):
            (ROOT/name/folder).mkdir(exist_ok=True,parents=True)
        jobs.extend((name,i) for i in seeds)
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','8'))) as pool:
        for i,_ in enumerate(pool.map(worker,jobs),1):
            if i%8==0:
                print(i,len(jobs),round(time.monotonic()-start,1),flush=True)
