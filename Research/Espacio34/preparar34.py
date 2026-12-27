"""Extraer las trayectorias congeladas de 32B y los colores de 33."""
from concurrent.futures import ProcessPoolExecutor
import json
import os
import sys
import time
import numpy as np
from extraer33 import worker
from simular34 import ROOT,SETS,design
from series33 import one


def process(bank):
    first,n=SETS[bank]
    count=sum(1 for seed in range(first,first+n) for _ in design(seed,bank))
    out=ROOT/'trazas'/bank
    out.mkdir(exist_ok=True,parents=True)
    folder=ROOT/bank
    deadline=time.monotonic()+7200
    with ProcessPoolExecutor(int(os.getenv('NCPU','5'))) as pool:
        while True:
            if time.monotonic()>deadline:
                raise TimeoutError(bank)
            path=folder/'truth.jsonl'
            if not path.exists():
                time.sleep(3)
                continue
            # Solo se abren videos ya cerrados por FFmpeg. El lector recibe la ruta.
            keys=[json.loads(line)['key'] for line in path.read_bytes().split(b'\n')[:-1]]
            if len(keys)>count or len(set(keys))!=len(keys):
                raise ValueError('Manifiesto inconsistente')
            jobs=[(folder/'clips'/(k+'.mp4'),None,out/(k+'.npz')) for k in keys if not (out/(k+'.npz')).exists()]
            if jobs:
                list(pool.map(worker,jobs,chunksize=4))
                print(bank,len(keys),'de',count,flush=True)
            if len(keys)==count:
                break
            time.sleep(2)
        files=sorted(out.glob('*.npz'))
        if len(files)!=count:
            raise ValueError('Extracción incompleta')
        rows=list(pool.map(one,files,chunksize=6))
    dest=ROOT/'series'
    dest.mkdir(exist_ok=True)
    keys,hashes,reasons,data=zip(*rows,strict=True)
    old,raw,info=map(np.stack,zip(*(d for d in data if d is not None),strict=True))
    with (dest/(bank+'.part')).open('wb') as f:
        np.savez(f,keys=keys,hashes=hashes,reasons=reasons,x=old,raw=raw,info=info)
    (dest/(bank+'.part')).replace(dest/(bank+'.npz'))
    print(bank,'listo',flush=True)


if __name__=='__main__':
    for b in sys.argv[1:]:
        process(b)
