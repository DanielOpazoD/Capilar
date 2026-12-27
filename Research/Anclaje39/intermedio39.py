"""Una segunda comprobación un segundo después de un cambio verosímil y aún sin fijar."""
from concurrent.futures import ProcessPoolExecutor
import json
import os
import sys
import time
import numpy as np
import torch
from observar38 import decode,observe
from inferir37 import initial_frame
from observar39 import save,snapshots,ROOT
from extraer39 import folder


def revisit(node):
    if 'obs' not in node or node['meta']['tick']>=39:
        return False
    q = node['obs']
    return (q['signal']>2. and q['witness']>2.5 and q['exc']>.045
            and q['regional']>.030 and q['glareBody']<.09 and q['phase_last']<-1.6
            and q['phase_conf']>-3. and q['frac_future']<.80
            and q['end']-q['phase_history']<9. and abs(q['rest_ratio'])<.40)


def probe(path,ticks):
    if not ticks:
        return []
    t,small,precise = decode(path)
    ref = initial_frame(path)
    rows = []
    for tick in ticks:
        if t[-1]+1.e-7<tick:
            continue
        n = np.searchsorted(t,tick+1.e-7,side='right')
        m,x = observe(t[:n],small[:n],precise[:n])
        rows.append((dict(m,tick=tick),x,ref))
    return snapshots(rows)


def pending(job):
    torch.set_num_threads(1)
    name,p = job
    target = ROOT/name/'pares'/(p.stem+'.json')
    if target.exists():
        return
    payload = json.loads(p.read_text())
    if name=='anterior':
        history = payload
        from banco37 import ROOT as base
        options = [base/b/'clips'/(p.stem+'.mp4') for b in ('desarrollo','mesetaDev')]
        path = next(q for q in options if q.is_file())
    else:
        history = payload[p.stem] if name in ('ajuste','riesgo') else payload['history']
        path = folder(name)/(p.stem+'.mp4')
    ticks = [z['meta']['tick']+1 for z in history if revisit(z)]
    save(target,probe(path,ticks))


def group(bank):
    split = ('vistas' if bank in ('ajuste','riesgo') else '' if bank=='anterior' else 'comparador')
    return sorted((ROOT/bank/split).glob('*.json'))


def run(names):
    with ProcessPoolExecutor(int(os.getenv('NCPU','4'))) as pool:
        for name in names:
            (ROOT/name/'pares').mkdir(exist_ok=True,parents=True)
            jobs = [(name,p) for p in group(name) if not (ROOT/name/'pares'/(p.stem+'.json')).exists()]
            for i,_ in enumerate(pool.map(pending,jobs),1):
                if i%50==0 or i==len(jobs):
                    print(name,i,len(jobs),flush=True)


if __name__=='__main__':
    run(sys.argv[1:])
