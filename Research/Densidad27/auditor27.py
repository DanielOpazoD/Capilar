"""Comprobar testigos retenidos y perfilar la curva física, sin leer etiquetas."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json
import sys
import numpy as np
from optica27 import decompose,valid
from perfil27 import cross_reference,summary


def one(path):
    with np.load(path) as f:
        obs=dict(f)
    data=dict(key=path.stem,hash=str(obs['digest']))
    if valid(obs):
        s=decompose(obs)
        data.update(summary(s),check=cross_reference(obs,s))
    return data


def run(z,src,s):
    paths=sorted((src/s/'cache').glob('*.npz'))
    if not paths:
        raise ValueError('Sin entradas')
    with (z/(s+'-fisica.jsonl')).open('x') as f,ProcessPoolExecutor(5) as pool:
        for r in pool.map(one,paths,chunksize=5):
            print(json.dumps(r,allow_nan=False),file=f)
    print(s,len(paths),flush=True)


if __name__=='__main__':
    for s in sys.argv[3:]:
        run(Path(sys.argv[1]),Path(sys.argv[2]),s)
