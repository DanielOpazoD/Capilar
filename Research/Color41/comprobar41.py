"""Auditoría de todos los cierres, incluida la identidad de los fotogramas de los pares."""
from concurrent.futures import ProcessPoolExecutor
from itertools import groupby
import json
import os
import time
import sys
import torch
import numpy as np
from comprobar40 import replay,frame_scan
from analizar41 import inspect
from registros41 import bank
from politica41 import timeline,config,ACTIVE,DONE,STALLED
from banco41 import ROOT,frames
from gemelos41 import decode_checked,coordinates,grid,identical
from cromatico41 import latest
from observar39 import save


def twin(row):
    name = row['bank']
    if name=='pausa':
        return None
    base = ROOT/name
    s = json.loads((base/(str(row['group'])+'.json')).read_text())
    r = next(v for v in s if v['key']==row['key'])
    if r['slot'] or not r['T']:
        return None
    c = next(v for v in s if v['kind']=='control')
    assert identical(r,c)
    t,im,raw = decode_checked(base,r)
    tc,_,other = decode_checked(base,c)
    assert np.array_equal(tc,t)
    n = np.searchsorted(t,row['value']['at']+1.e-7,side='right')
    track = coordinates(t,im,n)
    x = grid(t,raw,n,track)
    y = grid(t,other,n,track)
    assert np.array_equal(x[:,-1],y[:,-1])
    photo = row['value']['color']
    assert abs(latest(x)-photo['observed'])<1.e-6
    truth = latest(y)
    return dict(truth=truth,recent=abs(photo['observed']-truth),model=abs(photo['limit']-truth),
                inside=abs(photo['limit']-truth)<=photo['radius'])


def single(row):
    torch.set_num_threads(1)
    out = replay(row,inspect,ROOT)
    return dict(out,photo=twin(row))


def matched(items):
    torch.set_num_threads(1)
    a,b = items
    assert a['seed']==b['seed'] and a['kind']=='reanudado' and b['kind']=='incompleto'
    files = [ROOT/'pausa'/'clips'/(s['key']+'.mp4') for s in items]
    end = a['start']+a['resume']
    return dict(seed=a['seed'],frames=frame_scan(files,end,a['fps']),end=end)


def check(name):
    if name=='pares':
        jobs = [list(rows) for _,rows in groupby(frames('pausa'),lambda r:r['seed'])]
        fn = matched
    else:
        assert name=='relectura'
        jobs = [r for r in json.loads((ROOT/'cierres.json').read_text()) if r['arm']=='41' and r['value']]
        fn = single
    rows = []
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.environ.get('NCPU','10'))) as pool:
        for i,row in enumerate(pool.map(fn,jobs),1):
            rows.append(row)
            if i%10==0:
                print(name,i,len(jobs),round(time.monotonic()-start,1),flush=True)
    if name=='pares':
        cfg = config()
        traces = {s['key']:list(timeline(seq,cfg)) for s,seq,*_ in bank('pausa')}
        for (a,b),r in zip(jobs,rows,strict=True):
            end = r['end']
            x,y = (traces[s['key']] for s in (a,b))
            stops = [[(v['at'],v['state'],v['reason'],bool(v['event'])) for v in t if v['at']<=end] for t in (x,y)]
            pause = [z for z in stops[0] if z[0]>=a['start']+a['pause']+2.]
            r.update(ticks=len(stops[0]),identical=stops[0]==stops[1],premature=any(z[3] for s in stops for z in s),
                     false_done=any(z[1]==DONE for s in stops for z in s),recognized=any(z[1]==STALLED for z in pause),
                     active=any(v['state']==ACTIVE and end<v['at']<a['start']+a['T'] for v in x),
                     done=any(v['state']==DONE and v['at']>=a['start']+a['T'] for v in x),
                     stalled_after=any(v['state']==STALLED and v['at']>end for v in y))
    save(ROOT/(name+'.json'),rows)
    if rows:
        print(name,len(rows),{k:sum(r[k] for r in rows) for k,v in rows[0].items()
                           if isinstance(v,bool) or k in ('frames','ticks')},flush=True)


if __name__=='__main__':
    for name in sys.argv[1:]:
        check(name)
