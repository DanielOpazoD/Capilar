"""Repetir cada cierre sobre un MP4 cortado físicamente. Pruebas adicionales por intervención."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import os,sys,time,json,tempfile
import torch
import numpy as np
from referencia36 import cut
from espacial44 import identity
from analizar47 import measure,matches
from banco47 import decode,initial_frame,save
from examen47 import BANKS,check

def agreement(a,b):
    if isinstance(a,dict):
        return a.keys()==b.keys() and all(agreement(a[k],b[k]) for k in a)
    if isinstance(a,list):
        return len(a)==len(b) and all(agreement(x,y) for x,y in zip(a,b,strict=True))
    return abs(a-b)<1.e-4 if isinstance(a,(float,int)) else a==b

def read_trace(folder,k):
    return json.loads((folder/'trazas'/(k+'.json')).read_text())

def work(job):
    torch.set_num_threads(1)
    folder,r,extra = job
    key = r['key']
    p = folder/'clips'/(key+'.mp4')
    trace = read_trace(folder,key)
    known = {k:r['predictions'][k]['value'] for k in ('47','47B') if r['predictions'][k]['value']}
    out = []
    for tick in sorted({e['at'] for e in known.values()}):
        n = tick*r['fps']+1
        with tempfile.TemporaryDirectory() as tmp:
            q = Path(tmp)/'prefijo.mp4'
            cut(p,q,n)
            prefix = decode(q)
            assert len(prefix[0])==n
            ev,b,_ = measure(*prefix,initial_frame(q),full=True)
        original = [a for a in trace if a['at']<=tick]
        same = agreement(original,b)
        tail = None
        if extra:
            t,im,raw = decode(p)
            im[n:] = 255
            raw[n:] = 255.
            alt,steps,_ = measure(t,im,raw,initial_frame(p),full=True)
            tail = agreement(original,[a for a in steps if a['at']<=tick])
        for name,e in known.items():
            if e['at']==tick:
                out.append(dict(key=key,arm=name,cut=matches(e,ev[name]),history=same,
                     tail=None if not extra else tail and matches(e,alt[name]),site=identity(r,e)))
    return out

def run(name):
    check()
    folder = BANKS[name][0]
    allrows = json.loads((folder/'resultados.json').read_text())
    jobs = []
    for r in allrows:
        post = r['predictions']
        if post['47']['value'] or post['47B']['value']:
            jobs.append((folder,r,len(jobs)%6==0))
    res = []
    start = time.monotonic()
    audit = folder/'cortes'
    audit.mkdir(exist_ok=True)
    jobs = [q for q in jobs if not (audit/(q[1]['key']+'.json')).is_file()]
    with ProcessPoolExecutor(int(os.getenv('NCPU','12'))) as pool:
        for i,items in enumerate(pool.map(work,jobs),1):
            save(audit/(items[0]['key']+'.json'),items)
            if i%20==0 or i==len(jobs):
                print(name,i,len(jobs),round(time.monotonic()-start,1),flush=True)
    for q in sorted(audit.glob('*.json')):
        res.extend(json.loads(q.read_text()))
    assert len(res)==sum(bool(r['predictions'][k]['value']) for r in allrows for k in ('47','47B'))
    save(folder/'auditoria.json',res)
    print(name,len(res),sum(not e['cut'] or not e['history'] or e['tail']==False for e in res),flush=True)

if __name__=='__main__':
    for b in sys.argv[1:] or BANKS:
        run(b)
