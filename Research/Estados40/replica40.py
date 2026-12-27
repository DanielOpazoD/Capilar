"""Segunda cohorte. Conserva la distribución previa y reserva semillas nuevas."""
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch
import time
import json
import os
import torch
from banco40 import ROOT,Movie,specs,SETS
from observar39 import save
from extraer40 import extract

GROUPS = {'replica':('examen',range(1250001,1250097)),'estres':('dificil',range(1260001,1260033)),
          'gemelos':('pares',range(1270001,1270017))}


def scenes(name):
    for seed in GROUPS[name][1]:
        yield from json.loads((ROOT/name/f'{seed}.json').read_text())


def work(job):
    torch.set_num_threads(1)
    name,seed = job
    bank,families = GROUPS[name]
    base = ROOT/name
    dest = base/f'{seed}.json'
    if not dest.exists():
        # Sustituir solo el rango dentro del generador de especificaciones en este proceso.
        with patch.dict(SETS,{bank:families}):
            items = list(specs(bank,seed))
        movie = Movie(items[0])
        save(dest,[movie.render(s,base/'clips') for s in items])
    for s in json.loads(dest.read_text()):
        extract(name,s)


if __name__=='__main__':
    jobs = []
    for name,(_,ids) in GROUPS.items():
        for sub in ('clips','vistas'):
            (ROOT/name/sub).mkdir(parents=True,exist_ok=True)
        jobs.extend((name,i) for i in ids)
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.environ.get('NCPU','12'))) as pool:
        for j,_ in enumerate(pool.map(work,jobs),1):
            if j%8==0:
                print(j,len(jobs),round(time.monotonic()-start,1),flush=True)
