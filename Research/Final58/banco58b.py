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
ROOT = HERE.parents[1]/'build/r58b'
OUT = HERE.parents[2]/'outputs/Capilar-58'
SPLIT = dict(examen=(1598001,64,12),transferencia=(1598101,32,4),desafio=(1598201,32,5),
          luz=(1598301,32,8),doble=(1598401,16,8),final=(1598501,24,6))
BANK = {k:(ROOT/k,range(a,a+b)) for k,(a,b,_) in SPLIT.items()}
EXAMS = tuple(BANK)
def verify():
    from banco58 import BANK as a
    from examen58 import sealed
    sealed()
    ids = [i for _,v in BANK.values() for i in v]
    assert len(ids)==len(set(ids))==200 and min(ids)>max(i for _,v in a.values() for i in v)
    assert sum(len(BANK[k][1])*SPLIT[k][2] for k in EXAMS)==1584

def render(job):
    k,s,h = job
    if k=='final':
        import frente58
        with patch.multiple(frente58,ROOT=ROOT,BANK=BANK):
            frente58.terminal(k,s,h)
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
