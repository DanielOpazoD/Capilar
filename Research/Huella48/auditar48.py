"""Contrastar el MP4 original con un prefijo cortado en el instante de emisión."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import os,tempfile,sys,time
import torch
import numpy as np
from referencia36 import cut
from analizar48 import decode,initial_frame,matches,run
from examen48 import sealed,read,ROOT,save,SETS

def worker(r):
    torch.set_num_threads(1)
    path = ROOT/r['source']/'clips'/(r['key']+'.mp4')
    e = r['predictions']['48']['value']
    n = round(e['at']*r['fps'])+1
    with tempfile.TemporaryDirectory() as tmp:
        q = Path(tmp)/'recorte.mp4'
        cut(path,q,n)
        t,small,raw = decode(q)
        assert len(t)==n and abs(t[-1]-e['at'])<1.e-5
        ev,_ = run(t,small,raw,initial_frame(q))
    future = None
    if e['branch']=='huella 48' or r['seed']%10==0:
        t,small,raw = decode(path)
        if n<len(t):
            small[n:] = 255
            raw[n:] = 255.
            tail,_ = run(t,small,raw,initial_frame(path))
            future = matches(e,tail)
    return dict(key=r['key'],corte=matches(e,ev),futuro=future,
                via=e['branch'],at=e['at'],recortado=ev)

if __name__=='__main__':
    sealed()
    for name in sys.argv[1:] or SETS:
        rows = [r for r in read(name) if r['predictions']['48']['value']]
        with ProcessPoolExecutor(int(os.getenv('NCPU','7'))) as pool:
            out = list(pool.map(worker,rows,chunksize=3))
        save(ROOT/(name+'-auditado.json'),out)
        print(name,len(out),sum(v['corte'] for v in out),sum(v['futuro'] is not None for v in out),
            sum(v['futuro'] is False for v in out),flush=True)
