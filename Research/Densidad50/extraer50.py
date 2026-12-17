"""Solo imágenes y seguimiento. Las etiquetas no se almacenan con el mapa."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import os,time,sys,json
import numpy as np
from banco45 import load_track
from base49 import records,SENSOR,PILOT
from replica49 import PATHS,HANDS
from banco50 import ROOT,HERE,EXAM,verify
from malla50 import build

def rows(name):
    if name=='replica':
        for i in HANDS:
            for pair in json.loads((PATHS[0]/f'{i}.json').read_text()):
                yield PATHS[1],pair[1]
    else:
        yield from records(({'sensor':SENSOR,'piloto':PILOT,'examen':EXAM}[name],))

def extract(it):
    folder,r,dest = it
    path = folder/'clips'/(r['key']+'.mp4')
    out = dest/(r['key']+'.npz')
    if out.exists():
        return
    assert sha256(path.read_bytes()).hexdigest()==r['sha256']
    z = load_track(folder/(r['key']+'.npz'))
    v = build(path,z)
    with out.with_suffix('.tmp').open('wb') as f:
        np.savez(f,**(v or {}))
    out.with_suffix('.tmp').replace(out)

def execute(name):
    dest = ROOT/('denso-'+name)
    dest.mkdir(exist_ok=True,parents=True)
    tag = dest/'sello'
    h = sha256((HERE/'malla50.py').read_bytes()).hexdigest()
    if not tag.exists():
        tag.write_text(h)
    assert tag.read_text()==h
    start = time.monotonic()
    jobs = [(f,r,dest) for f,r in rows(name)]
    with ProcessPoolExecutor(int(os.getenv('NCPU','5'))) as pool:
        for i,_ in enumerate(pool.map(extract,jobs,chunksize=4),1):
            if i%192==0 or i==len(jobs):
                print(name,i,round(time.monotonic()-start,1),flush=True)

if __name__=='__main__':
    verify()
    for name in sys.argv[1:]:
        execute(name)
