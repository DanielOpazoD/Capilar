"""Particiones nuevas. Se hereda el generador completo de 53, sin cambiar la óptica."""
from pathlib import Path
from hashlib import sha256
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch
import os,sys,time
import banco53 as prev
from banco53 import save,records
from replica53 import HANDS as LAST

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]/'build/r54'
OUT = HERE.parents[2]/'outputs/Capilar-54'
BANK = {k:(ROOT/k,range(start,start+n)) for k,start,n in [
    ('piloto',1550001,64),('examen',1551001,240),('transferencia',1552001,120),
    ('limite',1553001,48),('desafio',1554001,240)]}
EXAMS = tuple(k for k in BANK if k!='piloto')

def verify():
    prev.verify()
    used = set(LAST)
    for _,seeds in prev.BANK.values():
        used.update(seeds)
    for _,seeds in BANK.values():
        assert not used.intersection(seeds)
        used.update(seeds)
    with patch.dict(prev.BANK,BANK):
        prev.verify()

def render(job):
    with patch.dict(prev.BANK,BANK):
        prev.simulate(job)

def main(names):
    verify()
    sources = [__file__,prev.__file__,prev.original.__code__.co_filename,prev.old.__file__,
               prev.old.cam.__file__,prev.challenge.__code__.co_filename]
    h = sha256(b''.join(Path(file).read_bytes() for file in sources)).hexdigest()
    tasks = []
    for name in names:
        folder,seeds = BANK[name]
        (folder/'clips').mkdir(parents=True,exist_ok=True)
        tag = folder/'sello'
        if not tag.exists():
            tag.write_text(h)
        assert tag.read_text()==h
        tasks.extend((name,s) for s in seeds)
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','12'))) as pool:
        for i,_ in enumerate(pool.map(render,tasks),1):
            if i%8==0 or i==len(tasks):
                print(i,tasks[i-1][0],round(time.monotonic()-start,1),flush=True)

if __name__=='__main__':
    main(sys.argv[1:] or list(BANK))
