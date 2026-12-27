"""Calcular cada predicción sin ninguna etiqueta, y puntuar después."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import os,json
import numpy as np
from banco46 import ROOT,HERE,SERIES,records,save
from preparar46 import read,examples
from analizar46 import process,ARMS
from examenE45 import check as prior
from examenB45 import isolated
from neurona46 import model

def seal():
    prior()
    for file,folder in (('codigo.sha256',HERE),('modelos.sha256',ROOT)):
        for line in (HERE/file).read_text().splitlines():
            sha,name = line.split()
            assert sha256((folder/name).read_bytes()).hexdigest()==sha,name

def run(job):
    bank,key = job
    folder = ROOT/bank
    old,views,z = read(folder,key)
    # El último tick completo en cualquier MP4 de las dos series es 39.
    return process(old,views,z,39.)

def evaluate():
    seal()
    seen = {r['seed'] for r,_ in examples()}
    with ProcessPoolExecutor(int(os.getenv('NCPU','9'))) as pool:
        for name in SERIES:
            rows = list(records(name))
            seeds = {r['seed'] for r in rows}
            assert len(seeds)==len(SERIES[name])==len(rows)//2
            assert not (seeds & seen)
            seen |= seeds
            assert len({r['key'] for r in rows})==len(rows)
            assert len({r['sha256'] for r in rows})==len(rows)
            jobs = [(name,r['key']) for r in rows]
            values = list(pool.map(run,jobs,chunksize=4))
            for r,(events,f) in zip(rows,values,strict=True):
                r.update(bank=name,predictions={k:isolated(events[k],r) for k in ARMS},forecast=f)
                p = r['predictions']
                assert all(p['46'][k]==p['45E'][k] for k in ('ok','fp','early','late'))
                assert all(e is None or 0.<e['t90']<=e['at']-e['onset']+1.e-7 for e in events.values())
            save(ROOT/name/'lecturas.json',rows)
            print(name,len(rows),flush=True)

if __name__=='__main__':
    evaluate()
