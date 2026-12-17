"""Réplica del ensayo de frontera tras fijar y evaluar el candidato D."""
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch
import os
import time
import json
import frontera45 as f
import examenD45 as exam
from resumen43 import metrics,compare

NAME = 'replica'
IDS = range(1454001,1454193)
BASE = f.ROOT/NAME


def make(seed):
    with patch.multiple(f,NAME=NAME,IDS=IDS,BASE=BASE):
        return f.create(seed)


def run():
    for sub in ('entradas','manos','estable','lectores','clips'):
        (BASE/sub).mkdir(exist_ok=True,parents=True)
    lock = BASE/'sellos.json'
    if not lock.exists():
        f.save(lock,f.seal())
    assert json.loads(lock.read_text())==f.seal()
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.environ.get('NCPU','13'))) as pool:
        items = []
        for j,p in enumerate(pool.map(make,IDS),1):
            items.append(p)
            if j%16==0:
                print(j,round(time.monotonic()-start,1),flush=True)
    f.save(BASE/'pixeles.json',items)
    with patch.multiple(exam,NAME=NAME,IDS=IDS,BASE=BASE):
        exam.check()
        rows = list(exam.test())
    assert len(rows)==384
    f.save(BASE/'resultados.json',rows)
    for k in rows[0]['predictions']:
        print(k,metrics(rows,k))
    print(compare(rows,'44','45D'))


if __name__=='__main__':
    run()
