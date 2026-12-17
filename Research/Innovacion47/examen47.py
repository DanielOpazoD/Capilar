"""Puntuar los videos solo tras congelar el análisis. Sin etiquetas en el lector."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import json,os,sys,time
import torch
import numpy as np
from banco47 import ROOT,HERE,EXAM,SEEDS,save,convert
from reflejos47 import STRESS,IDS
from banco45 import load_track
from analizar47 import process,ARMS
from examen46 import seal as seal46
from examenB45 import isolated
from banco46 import seal as inputs

BANKS = {'examen':(EXAM,SEEDS),'reflejo':(STRESS,IDS)}

def check():
    seal46()
    for k,folder in [('codigo',HERE),('fases',ROOT),('escalas',ROOT),('pesos',ROOT)]:
        for row in (HERE/(k+'.sha256')).read_text().splitlines():
            sha,name = row.split()
            if sha256((folder/name).read_bytes()).hexdigest()!=sha:
                raise ValueError(name)

def study(folder,ids):
    seen = set()
    for i in ids:
        for r in json.loads((folder/'manos'/f'{i}.json').read_text()):
            assert r['seed']==i and r['sha256'] not in seen
            seen.add(r['sha256'])
            yield r

def work(job):
    torch.set_num_threads(1)
    folder,k = job
    seq = convert(json.loads((folder/'lectores'/(k+'.json')).read_text()))
    inp = json.loads((folder/'entradas'/(k+'.json')).read_text())
    z = load_track(folder/'estable'/(k+'.npz'))
    events,trace,quality = process(seq,inp,z,39.95,True)
    save(folder/'trazas'/(k+'.json'),trace)
    return events,quality

def test(bank):
    check()
    folder,ids = BANKS[bank]
    stamp = json.loads((folder/'sellos.json').read_text())
    file = 'banco47.py' if bank=='examen' else 'reflejos47.py'
    assert stamp['prior']==inputs() and stamp['generator']==sha256((HERE/file).read_bytes()).hexdigest()
    assert not set(SEEDS)&set(IDS)
    for name in ('curso','desarrollo'):
        with np.load(ROOT/(name+'.npz'),allow_pickle=False) as data:
            assert not set(ids)&set(data['g'])
    (folder/'trazas').mkdir(exist_ok=True)
    records = list(study(folder,ids))
    assert len(records)==(768 if bank=='examen' else 192)
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','7'))) as pool:
        results = list(pool.map(work,[(folder,r['key']) for r in records],chunksize=4))
    print(bank,len(results),round(time.monotonic()-start,1),flush=True)
    for r,(events,scores) in zip(records,results,strict=True):
        r['predictions'] = {k:isolated(events[k],r) for k in ARMS}
        r['forecast_metrics'] = scores
        for e in events.values():
            assert not e or 0.<e['t90']<=e['at']-e['onset']+1.e-7
    save(folder/'resultados.json',records)

if __name__=='__main__':
    for b in sys.argv[1:] or BANKS:
        test(b)
