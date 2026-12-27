"""Caché de observaciones ciegas. Los nombres opacos son los únicos identificadores."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import argparse
import json
import time
import observar25


def collect(root,previous,split,n,follow):
    src = root/split
    out = src/'cache'
    out.mkdir(parents=True,exist_ok=False)
    done = set()
    end = time.monotonic()+1200
    with ProcessPoolExecutor(6,initializer=observar25.init,initargs=(previous,)) as pool:
        while len(done)<n:
            if time.monotonic()>end:
                raise TimeoutError('Faltan archivos')
            index = src/'truth.jsonl'
            # El índice publica una línea terminada al cerrar el codificador.
            data = index.read_bytes().split(b'\n')[:-1] if index.exists() else []
            keys = [json.loads(line)['key'] for line in data]
            if len(set(keys))!=len(keys) or len(keys)>n:
                raise ValueError('Índice incorrecto')
            if len(keys)<n and not follow:
                raise ValueError('Faltan archivos')
            todo = sorted(set(keys)-done)
            if len(todo)<18 and len(keys)<n:
                time.sleep(2)
                continue
            list(pool.map(observar25.cache,((src/'clips'/(key+'.mp4'),out) for key in todo),chunksize=2))
            done.update(todo)
    print(split,len(done),flush=True)


if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument('root',type=Path)
    p.add_argument('previous',type=Path)
    p.add_argument('--follow',action='store_true')
    a = p.parse_args()
    for split,n in [('piloto',240),('aprender',1440),('calibrar',96),('prueba',720),('externo',480)]:
        collect(a.root,a.previous,split,n,a.follow)
