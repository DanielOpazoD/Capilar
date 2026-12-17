"""Repetición después del examen. Mismos dos generadores y mismo lector sellado."""
import json,os,time
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
from banco54 import HERE,ROOT,BANK,verify,render,save
from preparar54 import pool_init,work,read,tag
from examen54 import sealed,score,report
from verificar54 import check

NEW = {'principal':('examen',range(1555001,1555097)),'variable':('transferencia',range(1556001,1556145))}
def batch(k):
    name,ids = NEW[k]
    return name,ROOT/('replica-'+k),ids

def seal():
    with patch.dict(BANK,{k:batch(k)[1:] for k in NEW}):
        verify()
    return sha256(sealed().encode()+Path(__file__).read_bytes()+(HERE/'Replica.md').read_bytes()).hexdigest()

def process(job):
    k,i,h = job
    name,folder,ids = batch(k)
    with patch.dict(BANK,{name:(folder,ids)}):
        render((name,i))
        work((name,i,h))

def replay(job):
    k,r,h = job
    name,folder,ids = batch(k)
    with patch.dict(BANK,{name:(folder,ids)}):
        return check((name,r,h))

def main():
    pool_init()
    h = seal()
    th = tag()
    start = time.monotonic()
    jobs = []
    for k in NEW:
        name,folder,ids = batch(k)
        (folder/'clips').mkdir(parents=True,exist_ok=True)
        stamp = folder/'sello'
        if not stamp.exists():
            stamp.write_text(h)
        assert stamp.read_text()==h
        jobs += [(k,i,th) for i in ids]
    with ProcessPoolExecutor(int(os.getenv('NCPU','10')),initializer=pool_init) as pool:
        for i,_ in enumerate(pool.map(process,jobs),1):
            if i%8==0:
                print('manos',i,round(time.monotonic()-start,1),flush=True)
        for k in NEW:
            name,folder,ids = batch(k)
            with patch.dict(BANK,{name:(folder,ids)}):
                items = score(name,read(name,th),pool)
            assert len(items)==len(ids)*(12 if k=='principal' else 4)
            proofs = list(pool.map(replay,[(k,r,h) for r in items]))
            assert h==seal()
            save(ROOT/('replica-'+k+'.json'),dict(seal=h,rows=items,proof=proofs))
            report(k,items)

if __name__=='__main__':
    main()
