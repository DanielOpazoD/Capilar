"""Auditar el archivo recortado antes del seguimiento y la sustitución del futuro."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json,os,tempfile,time
import torch
import numpy as np
from referencia36 import cut
from espacial44 import identity
from banco46 import decode,initial_frame,ROOT,SERIES,save
from analizar46 import measure,matches
from examen46 import seal

def fresh(r):
    torch.set_num_threads(1)
    key = r['key']
    path = ROOT/r['bank']/'clips'/(key+'.mp4')
    known = {k:p['value'] for k,p in r['predictions'].items() if p['value']}
    t,im,raw = decode(path)
    rest = initial_frame(path)
    full,_ = measure(t,im,raw,rest)
    result = []
    for tick in sorted({u['at'] for u in known.values()},reverse=True):
        n = int(np.searchsorted(t,tick+1.e-7,side='right'))
        assert abs(t[n-1]-tick)<.001 and n<len(t)
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp)/'corte.mp4'
            cut(path,file,n)
            prefix = decode(file)
            assert len(prefix[0])==n
            short,_ = measure(*prefix,initial_frame(file))
        im[n:] = 255
        raw[n:] = 255.
        alt,_ = measure(t,im,raw,rest)
        for k,e in known.items():
            if e['at']==tick:
                result.append(dict(key=key,model=k,same=matches(e,full[k]),short=matches(e,short[k]),
                    future=matches(e,alt[k]),identity=identity(r,e)))
    return result

def forecast(r):
    torch.set_num_threads(1)
    key = r['key']
    path = ROOT/r['bank']/'clips'/(key+'.mp4')
    pred = r['forecast']['first']
    tick = pred['at']
    n = round(tick*r['fps'])+1
    with tempfile.TemporaryDirectory() as tmp:
        file = Path(tmp)/'antes.mp4'
        cut(path,file,n)
        prefix = decode(file)
        assert len(prefix[0])==n
        es,f = measure(*prefix,initial_frame(file))
    other = f['first']
    same = bool(other and other['at']==tick and abs(pred['prediction']-other['prediction'])<1.e-4)
    return [dict(key=key,model='previo',same=same)]

def audit(name,fn):
    rows = json.loads((ROOT/name/'lecturas.json').read_text())
    jobs = [r for r in rows if (any(p['value'] for p in r['predictions'].values())
            if fn==fresh else r['forecast']['first'] is not None)]
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','13'))) as pool:
        result = []
        for i,items in enumerate(pool.map(fn,jobs),1):
            result.extend(items)
            if i%24==0 or i==len(jobs):
                print(name,fn.__name__,i,len(jobs),round(time.monotonic()-start,1),flush=True)
    save(ROOT/name/(fn.__name__+'.json'),result)

if __name__=='__main__':
    seal()
    for fn in (fresh,forecast):
        for name in SERIES:
            audit(name,fn)
