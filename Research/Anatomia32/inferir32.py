"""Inferencia de MP4 en bloque. Sin acceso a la tabla de referencia."""
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path
import json
import sys

import torch
from seguir32 import tracks,timed


def batch(work,bank):
    paths = sorted((work/bank/'clips').glob('*.mp4'))
    if not paths:
        raise ValueError('Faltan los MP4')
    torch.set_num_threads(2)
    with ProcessPoolExecutor(6) as p:
        data = list(p.map(partial(tracks,work=work),paths,chunksize=4))
    results = timed(data,work,adapt_clock=bank!='desarrollo' or (work/'politica32.json').exists())
    with (work/bank/'salida.jsonl').open('w') as out:
        for path,r in zip(paths,results,strict=True):
            print(json.dumps(dict(r,key=path.stem),allow_nan=False),file=out)
    print(bank,len(paths),flush=True)


if __name__=='__main__':
    for bank in sys.argv[2:]:
        batch(Path(sys.argv[1]),bank)
