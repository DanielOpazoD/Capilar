"""Procesar grupos de MP4 ya cerrados por el simulador, sin abrir etiquetas en el lector."""
import os
import time
import sys
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from extraer33 import ROOT,worker
from simular33 import BANK,design
from series33 import pack,freeze_baseline


def process(bank):
    first,n=BANK[bank]
    count=sum(len(list(design(seed,bank))) for seed in range(first,first+n))
    folder=ROOT/bank
    out=ROOT/'trazas'/bank
    out.mkdir(parents=True,exist_ok=True)
    deadline=time.monotonic()+3600
    with ProcessPoolExecutor(int(os.getenv('NCPU','5'))) as p:
        while True:
            if time.monotonic()>deadline:
                raise TimeoutError(bank)
            path=folder/'truth.jsonl'
            if not path.exists():
                time.sleep(3)
                continue
            # La escritura de la línea certifica que FFmpeg cerró el grupo.
            import json
            keys=[json.loads(line)['key'] for line in path.read_bytes().split(b'\n')[:-1]]
            if len(keys)>count or len(set(keys))!=len(keys):
                raise ValueError('Manifiesto inconsistente')
            jobs=[(folder/'clips'/(k+'.mp4'),None,out/(k+'.npz')) for k in keys if not (out/(k+'.npz')).exists()]
            if jobs:
                list(p.map(worker,jobs,chunksize=5))
                print(bank,len(keys),'de',count,flush=True)
            if len(keys)==count:
                break
            time.sleep(2)
    pack(bank)
    freeze_baseline(bank)


if __name__=='__main__':
    for name in sys.argv[1:]:
        process(name)
