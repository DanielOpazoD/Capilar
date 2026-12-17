"""Réplica independiente para pronosticar el avance latente del simulador."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
import json,os,time
import banco47 as b

REPLICA = b.ROOT/'replica'
IDS = range(1474001,1474097)
BANDS = ((2.,4.),(4.,7.),(7.,14.),(14.,22.))

def job(seed):
    with patch.multiple(b,SEEDS=IDS,EXAM=REPLICA,BANDS=BANDS):
        return b.make(seed)

if __name__=='__main__':
    start = time.monotonic()
    for k in ('manos','clips','estable','lectores','entradas'):
        (REPLICA/k).mkdir(exist_ok=True,parents=True)
    lock = REPLICA/'sellos.json'
    stamp = dict(prior=b.seal(),generator=sha256(Path(__file__).read_bytes()).hexdigest(),
                 original=sha256(Path(b.__file__).read_bytes()).hexdigest())
    if not lock.exists():
        b.save(lock,stamp)
    assert json.loads(lock.read_text())==stamp
    rows = []
    with ProcessPoolExecutor(int(os.getenv('NCPU','10'))) as pool:
        for i,q in enumerate(pool.map(job,IDS),1):
            rows.extend(q)
            if i%8==0:
                print(i,round(time.monotonic()-start,1),flush=True)
    b.save(REPLICA/'pixeles.json',rows)
