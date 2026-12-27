"""Banco independiente para extender la ventana de 14 a 24 s en un mismo archivo."""
from concurrent.futures import ProcessPoolExecutor
from collections import defaultdict
from pathlib import Path
from hashlib import sha256
import json
import sys
import numpy as np
import banco25,banco30

NAME='larga31'
SEED=31711
SIZE=120
SOURCE='d69a0c06433f7aacc7ae30a3980a610a6f56157ab9555d6a273ebdffbc1d53be'


def design():
    rng=np.random.default_rng(SEED+71)
    banco30.SETS[NAME]=(SEED,SIZE,10)
    times=rng.uniform(8.,10.,size=SIZE)
    for r in banco30.design(NAME):
        if r['slot']==3:
            r['cfg']['t90']=float(times[r['group']])
        yield r


def render24(job):
    # Extender sólo el bucle de fotogramas del renderizador 25 congelado.
    # El cambio se limita al módulo de un proceso trabajador y se revierte
    # incluso si falla FFmpeg. La cámara mantiene su estado durante el video.
    if sha256(Path(banco25.__file__).read_bytes()).hexdigest()!=SOURCE:
        raise ValueError('Se esperaba la versión congelada del simulador 25')
    row=job[1][0]
    fps=row['cfg']['fps']
    start=-row['source']['release']
    def timeline(*args):
        if args==(start,15*fps):
            return range(start,24*fps)
        return range(*args)
    if 'range' in vars(banco25):
        raise ValueError('El generador ya está intervenido')
    banco25.range=timeline
    try:
        output=banco30.render(job)
    finally:
        del banco25.range
    if any(len(r['truthXY'])!=24*fps for r in output):
        raise ValueError('Faltan fotogramas largos')
    return output


def make(d):
    dest=d/NAME/'clips'
    dest.mkdir(parents=True,exist_ok=False)
    jobs=defaultdict(list)
    for r in design():
        jobs[r['group']].append(r)
    with ProcessPoolExecutor(9) as pool,(dest.parent/'truth.jsonl').open('x') as f:
        for rows in pool.map(render24,((dest,g) for g in jobs.values())):
            for row in rows:
                print(json.dumps(row,allow_nan=False),file=f,flush=True)


if __name__=='__main__':
    make(Path(sys.argv[1]))
