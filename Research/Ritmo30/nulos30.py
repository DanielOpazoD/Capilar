"""Copia contrafáctica de las señales de calibración con ruido independiente."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import json
import sys

from banco30 import design,render,SETS
from observar30 import collect
from senal30 import extract

NAME='ruido30'
CONFIG=(30213,120,6)


def plan():
    for i,row in enumerate(design('cal30')):
        if row['control']:
            continue
        key=sha256(f'capilar30/ruido/{i}'.encode()).hexdigest()[:22]
        yield dict(row,key=key,original=row['key'],noiseSeed=CONFIG[0]*100000+i)


def generate(b):
    folder=b/NAME/'clips'
    folder.mkdir(exist_ok=False,parents=True)
    jobs={}
    for r in plan():
        jobs.setdefault(r['group'],[]).append(r)
    with ProcessPoolExecutor(4) as pool,(folder.parent/'truth.jsonl').open('x') as dest:
        for pack in pool.map(render,((folder,group) for group in jobs.values())):
            for row in pack:
                print(json.dumps(row,allow_nan=False),file=dest,flush=True)


if __name__=='__main__':
    b=Path(sys.argv[1])
    SETS[NAME]=CONFIG
    if len(sys.argv)==2:
        generate(b)
        collect(b,NAME)
        extract(b,NAME)
    elif sys.argv[2]!='perfiles':
        raise ValueError('Modo no reconocido')
    from perfil30 import batch
    batch(b,NAME)
