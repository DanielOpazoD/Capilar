"""Examen de Capilar 41. No se usa en el lector ni durante el ajuste."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
import json
import os
import time
import numpy as np
import torch
from banco40 import specs,SETS,Movie,curve as original
from extraer40 import extract
from observar39 import save

ROOT = Path(__file__).resolve().parents[2]/'build/r41'
GROUPS = {'nuevo':('examen',range(1310001,1310145)), 'limite':('dificil',range(1320001,1320041)),
          'pausa':('pares',range(1330001,1330025))}


def curve(t,s):
    if s['kind']=='positivo' and s.get('alternate'):
        # Familia adicional con cola algebraica. El parámetro T sigue siendo el cruce exacto.
        z = np.maximum(0.,np.asarray(t)/s['T'])
        return (1.+(10.**.4-1.)*z**s['power'])**(-2.5)
    return original(t,s)


class Video(Movie):
    def profile(self,t,r):
        return curve(t,r)


def cases(name,seed):
    bank,ids = GROUPS[name]
    with patch.dict(SETS,{bank:ids}):
        rows = list(specs(bank,seed))
    alternate = ((seed-ids.start)//4)%3==0 and name=='nuevo'
    power = float(np.random.default_rng([41123,seed]).uniform(.95,1.65))
    for r in rows:
        r.update(key=sha256(('41:'+r['key']).encode()).hexdigest()[:24],alternate=alternate,power=power)
        if alternate and r['T']:
            r['rest'] = r['T']*((10.**.8-1.)/(10.**.4-1.))**(1./power)
        if r['T']:
            assert abs(float(curve(r['T'],r))-.1)<1.e-7
            assert abs(float(curve(r['rest'],r))-.01)<1.e-7
    return rows


def create(job):
    name,seed = job
    torch.set_num_threads(1)
    folder = ROOT/name
    dest = folder/f'{seed}.json'
    if not dest.is_file():
        specs = cases(name,seed)
        sim = Video(specs[0])
        save(dest,[sim.render(r,folder/'clips') for r in specs])
    for s in json.loads(dest.read_text()):
        # El extractor de 40 acepta una carpeta absoluta. El nuevo banco queda separado.
        extract(folder,s)


def frames(name):
    for i in GROUPS[name][1]:
        yield from json.loads((ROOT/name/f'{i}.json').read_text())


if __name__=='__main__':
    jobs = []
    for name,(_,ids) in GROUPS.items():
        for sub in ('clips','vistas'):
            (ROOT/name/sub).mkdir(exist_ok=True,parents=True)
        jobs.extend((name,i) for i in ids)
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','11'))) as pool:
        for i,_ in enumerate(pool.map(create,jobs),1):
            if i%8==0 or i==len(jobs):
                print(i,len(jobs),round(time.monotonic()-start,1),flush=True)
