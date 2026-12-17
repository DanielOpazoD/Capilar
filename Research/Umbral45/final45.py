"""Tercera y última serie de pares independientes. Sin calcular cierres."""
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch
import os
import time
import json
import frontera45 as f

NAME = 'final'
IDS = range(1455001,1455193)
BASE = f.ROOT/NAME


def make(seed):
    with patch.multiple(f,NAME=NAME,IDS=IDS,BASE=BASE):
        return f.create(seed)


if __name__=='__main__':
    for sub in ('entradas','manos','estable','lectores','clips'):
        (BASE/sub).mkdir(exist_ok=True,parents=True)
    lock = BASE/'sellos.json'
    if not lock.exists():
        f.save(lock,f.seal())
    assert json.loads(lock.read_text())==f.seal()
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.environ.get('NCPU','14'))) as pool:
        items = []
        for j,p in enumerate(pool.map(make,IDS),1):
            items.append(p)
            if j%16==0:
                print(j,round(time.monotonic()-start,1),flush=True)
    f.save(BASE/'pixeles.json',items)
