"""Separación por mano, sin marcadores de la escena en los datos que consume el motor."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import os,json,sys,time
import numpy as np
from banco45 import load_track
from banco51 import ROOT as HISTORY
from preparar51 import files,cases as legacy,pool_init
from banco52 import ROOT,BANK,records,verify
from senal52 import capture
from base51 import baseline

def historical():
    # El piloto y el examen de 51 ya han sido vistos. Son material de desarrollo.
    for name in ('anteriores','curso','piloto','examen','desafio'):
        for f,r in legacy(name):
            val = (name=='examen' and r['seed']>=1522145) or (name=='desafio' and r['seed']%4==1)
            yield 'control' if val else 'curso',f,r

def cases(name):
    if name in ('curso','control'):
        for s,f,r in historical():
            if s==name:
                yield f,r
    else:
        folder,ids = BANK[name]
        for seed in ids:
            start = time.monotonic()
            while not (folder/f'{seed}.json').exists():
                if time.monotonic()-start>700:
                    raise TimeoutError(seed)
                time.sleep(3.)
            yield from records(((folder,[seed]),))

def prepare(task):
    name,folder,r = task
    key = r['key']
    dest = ROOT/'muestras'/(key+'.npz')
    if dest.exists():
        return
    path,meta = files(folder,r)
    z = load_track(meta)
    cached = None
    if name in ('curso','control'):
        e,h = json.loads((HISTORY/'previa'/(key+'.json')).read_text())
        with np.load(HISTORY/'medidas'/(key+'.npz'),allow_pickle=False) as data:
            cached = dict(data)
    else:
        assert sha256(path.read_bytes()).hexdigest()==r['sha256']
        e,h = baseline(path,z,r['cuts']['10']['47'])
    d,reason = capture(path,z,e,cached)
    header = json.dumps(dict(e=e,h=h,m=z['m'] if z else None,reason=reason),allow_nan=False)
    with dest.with_suffix('.part').open('wb') as f:
        np.savez(f,header=header,**d)
    dest.with_suffix('.part').replace(dest)

def read(r):
    with np.load(ROOT/'muestras'/(r['key']+'.npz'),allow_pickle=False) as a:
        packet = dict(a)
    return json.loads(str(packet.pop('header'))),packet

def main(names):
    verify()
    (ROOT/'muestras').mkdir(parents=True,exist_ok=True)
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','5')),initializer=pool_init) as pool:
        for name in names:
            tasks = [(name,f,r) for f,r in cases(name)]
            print(name,len(tasks),flush=True)
            for i,_ in enumerate(pool.map(prepare,tasks,chunksize=5),1):
                if i%500==0 or i==len(tasks):
                    print(name,i,round(time.monotonic()-start,1),flush=True)

if __name__=='__main__':
    main(sys.argv[1:] or ['curso','control','piloto','examen','transferencia'])
