"""Ventana fija para todos los grupos. No se selecciona por la decisión del lector."""
from concurrent.futures import ProcessPoolExecutor
import json,os,sys,time
from pathlib import Path
from hashlib import sha256
import numpy as np
from gradiente54 import vectors,DIMS
from banco54 import ROOT,HERE,prev
from replica54 import NEW,batch
from banco45 import load_track

def get(job):
    folder,key = job
    z = load_track(folder/(key+'.npz'))
    x = vectors(z)
    return None if x is None else (x,z['m']['onset'])

def build(name,bank,pool):
    digest = sha256((HERE/'gradiente54.py').read_bytes()+Path(__file__).read_bytes()).hexdigest()
    folder,people = bank
    rows = [r for i in people for r in json.loads((folder/(str(i)+'.json')).read_text())]
    xs,meta = [],[]
    it = pool.map(get,[(folder,r['key']) for r in rows],chunksize=10)
    for r,result in zip(rows,it,strict=True):
        if result is None:
            continue
        x,onset = result
        assert len(x)==DIMS[-1]
        # La etiqueta solo se forma una vez obtenidos los rasgos.
        ok = r['T'] is not None and onset+9.8>=r['start']+r['T']-1.e-7
        xs.append(x)
        meta.append([r['seed'],r['key'],r['variant'],int(r['spec']),r['T'] if ok else 0.])
    dest = ROOT/f'gradientes-{name}.npz'
    np.savez(dest,x=np.array(xs),meta=json.dumps(meta),n=len(rows),digest=digest)
    print(name,len(rows),len(xs),flush=True)

if __name__=='__main__':
    with ProcessPoolExecutor(int(os.getenv('NCPU','2'))) as pool:
        for k in sys.argv[1:]:
            build(k,batch(k)[1:] if k in NEW else prev.BANK[k],pool)
