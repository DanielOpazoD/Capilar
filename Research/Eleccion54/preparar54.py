"""Preparar las lecturas congeladas de 53. Ningún reloj de 54 interviene en esta etapa."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from unittest.mock import patch
import json,os,sys,time
import numpy as np
import observar53
from preparar51 import files,pool_init
from banco45 import load_track
from banco54 import ROOT,BANK,EXAMS,save,verify,records
from candidato53 import estimate,attach
from orden53 import chronological
from corregir53 import tag
from banco53 import ROOT as LAST

def work(job):
    k,s,seal = job
    f = ROOT/'previa'/f'{s}.json'
    if f.exists():
        assert json.loads(f.read_text())['tag']==seal
        return
    folder = BANK[k][0]
    path = folder/f'{s}.json'
    while not path.exists():
        time.sleep(1.0)
    rows = [r for _,r in records(((folder,[s]),))]
    with patch.object(observar53,'ROOT',ROOT):
        for r in rows:
            observar53.source((k,folder,r))
        items,b = observar53.assemble(rows)
    estimate([r['reader'] for r in items],b)
    for r in items:
        m = r['reader']
        if not m['calls']:
            continue
        video,track = files(folder,r)
        attach(m,b,video,load_track(track))
        new = chronological(video,m)
        if new is not m:
            assert len(new['calls'])==1 and abs(m['calls'][0]['at']-new['calls'][0]['at'])<1.e-6
            r['reader'] = new
    save(f,dict(tag=seal,rows=items))

def read(k,seal):
    rows = []
    for s in BANK[k][1]:
        packet = json.loads((ROOT/'previa'/f'{s}.json').read_text())
        assert packet['tag']==seal
        rows += packet['rows']
    assert len(rows)==len(set(r['key'] for r in rows))
    return rows

def prepare(keys):
    verify()
    seal = tag()
    for name in ['vistas','previa']:
        (ROOT/name).mkdir(exist_ok=True)
    jobs = [(k,s,seal) for k in keys for s in BANK[k][1]]
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','5')),initializer=pool_init) as pool:
        for i,_ in enumerate(pool.map(work,jobs),1):
            if i%8==0 or i==len(jobs):
                print(i,jobs[i-1][0],round(time.monotonic()-start,1),flush=True)
    assert seal==tag()

def training(k):
    if k=='piloto':
        return read('piloto',tag())
    if k=='anteriores':
        return json.loads((LAST/'resultados-historia.json').read_text())
    if k!='curso':
        raise ValueError('Solo desarrollo')
    a = json.loads((LAST/'resultados-piloto.json').read_text())
    for name in EXAMS:
        a += json.loads((LAST/f'orden-{name}.json').read_text())
    for p in sorted((LAST/'replica'/'prueba').glob('*.json')):
        a += json.loads(p.read_text())['rows']
    assert len(a)==7216 and len({r['seed'] for r in a})==1004
    return a

def signal(r,folder=ROOT):
    with np.load(folder/'vistas'/(r['key']+'.npz'),allow_pickle=False) as z:
        return z['dense']

if __name__=='__main__':
    prepare(sys.argv[1:] or list(BANK))
