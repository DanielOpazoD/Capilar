"""Manos nuevas. Ninguna de las anteriores, incluido el banco adicional de 57, se repite."""
from pathlib import Path
from hashlib import sha256
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch
import os,sys,time,json
import banco57 as old
from banco57 import pool_init,save,files,tag
from banco_gradiente57 import NEW
from orden57 import tag as previous_tag

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]/'build/r58'
OUT = HERE.parents[2]/'outputs/Capilar-58'
SPLIT = dict(piloto=(1590001,16,12),ensayo=(1590501,8,8),examen=(1591001,144,12),
    transferencia=(1592001,64,4),limite=(1593001,32,4),desafio=(1594001,80,5),
    luz=(1595001,72,8),doble=(1596001,48,8),final=(1597001,72,6))
BANK = {k:(ROOT/k,range(a,a+b)) for k,(a,b,_) in SPLIT.items()}
EXAMS = tuple(BANK)[2:]

def verify():
    old.verify()
    base = list(old.BANK.values())+list(NEW.values())
    ids = [s for _,ii in BANK.values() for s in ii]
    assert len(ids)==len(set(ids)) and min(ids)>max(s for _,ii in base for s in ii)
    assert sum(len(BANK[k][1])*SPLIT[k][2] for k in EXAMS)==3904
    assert sum(len(BANK[k][1]) for k in EXAMS)==512
    previous_tag()

def render(job):
    k,s,h = job
    if k=='final':
        from frente58 import terminal
        terminal(k,s,h)
    else:
        with patch.multiple(old,BANK=BANK,ROOT=ROOT,SPLIT=SPLIT):
            old.compute(job)

def main(names):
    verify()
    h = tag()
    tasks = []
    for f in ['previa','vistas']:
        (ROOT/f).mkdir(parents=True,exist_ok=True)
    for k in names:
        digest = Path(__file__).read_bytes()+previous_tag().encode()
        if k=='final':
            digest += (HERE/'frente58.py').read_bytes()
        code = sha256(digest).hexdigest()
        folder,ids = BANK[k]
        (folder/'clips').mkdir(parents=True,exist_ok=True)
        stamp = folder/'sello'
        if not stamp.exists():
            stamp.write_text(code)
        assert stamp.read_text()==code
        tasks.extend((k,i,h) for i in ids)
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','14')),initializer=pool_init) as pool:
        for j,_ in enumerate(pool.map(render,tasks),1):
            if j%8==0 or j==len(tasks):
                print(j,tasks[j-1][0],round(time.monotonic()-start,1),flush=True)
    assert tag()==h

if __name__=='__main__':
    main(sys.argv[1:] or list(BANK))
