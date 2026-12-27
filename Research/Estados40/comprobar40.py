"""Reabrir los MP4, comprobar la causalidad y auditar todas las cifras emitidas."""
from concurrent.futures import ProcessPoolExecutor
import json
import os
from pathlib import Path
import tempfile
import itertools
import sys
import cv2
import numpy as np
import torch
from referencia36 import cut
from banco40 import ROOT,frames
from observar39 import save
from observar38 import decode
from inferir37 import initial_frame
from analizar40 import inspect
from politica40 import timeline,policy,STALLED,ACTIVE,DONE


def frame_scan(paths,end,fps):
    cams = [cv2.VideoCapture(str(x),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,1]) for x in paths]
    common = 0
    try:
        for j in range(int(np.floor(end*fps+1.e-6))+1):
            (a,x),(b,y) = [cap.read() for cap in cams]
            if not (a and b and np.array_equal(x,y)):
                raise ValueError(f'Cuadros distintos antes de la reanudación en {paths}, {j}')
            common += 1
    finally:
        for cam in cams:
            cam.release()
    return common


def matched(items):
    torch.set_num_threads(1)
    a,b = items
    assert a['seed']==b['seed'] and a['kind']=='reanudado' and b['kind']=='incompleto'
    base = ROOT/'pares'
    f,g = (r['key'] for r in items)
    files = [base/'clips'/(s+'.mp4') for s in (f,g)]
    end = a['start']+a['resume']
    count = frame_scan(files,end,a['fps'])
    traces = [list(timeline(json.loads((base/'modelo'/(k+'.json')).read_text()),policy())) for k in (f,g)]
    stops = [[(v['at'],v['state'],v['reason'],v['event']) for v in t if v['at']<=end] for t in traces]
    pause = [z for z in stops[0] if z[0]>=a['start']+a['pause']+2.]
    detected = any(z[1]==STALLED for z in pause)
    resumed = [v for v in traces[0] if v['at']>end]
    return dict(seed=a['seed'],a=f,b=g,end=end,common=count,ticks=len(stops[0]),
        identical=stops[0]==stops[1],premature=any(z[3] for s in stops for z in s),
        false_done=any(z[1]==DONE for s in stops for z in s),
        pause=len(pause),recognized=detected,active=any(v['state']==ACTIVE and
        v['at']<a['start']+a['T'] for v in resumed),
        done=any(v['state']==DONE and v['at']>=a['start']+a['T'] for v in resumed),
        stalled_after=any(v['state']==STALLED and v['at']>end for v in traces[1]))


def replay(row,reader=inspect,root=ROOT):
    torch.set_num_threads(1)
    known = row['value']
    path = root/row['bank']/'clips'/(row['key']+'.mp4')
    t,im,precise = decode(path)
    rest = initial_frame(path)
    n = round(known['at']/np.median(np.diff(t)))+1
    assert abs(t[n-1]-known['at'])<.001 and n<len(t)
    full = reader(t,im,precise,rest)
    with tempfile.TemporaryDirectory() as tmp:
        file = Path(tmp)/'corte.mp4'
        cut(path,file,n)
        shortened = decode(file)
        assert len(shortened[0])==n
        short = reader(*shortened,initial_frame(file))
    im[n:] = 255
    precise[n:] = 255.
    altered = reader(t,im,precise,rest)
    event = full[-1]['event']
    matches = (event is not None and abs(event['t90']-known['t90'])<.0001 and
               all(event[k]==known[k] for k in ('at','onset','contact','branch')))
    return dict(key=row['key'],matches=matches,shortened=short==full,tail=altered==full,
                t90=event['t90'] if event else None,expected=known['t90'])


def check(name):
    if name=='pares':
        jobs = [list(rows) for _,rows in itertools.groupby(frames(name),lambda r:r['seed'])]
        fn = matched
    else:
        assert name=='relectura'
        jobs = [r for r in json.loads((ROOT/'cierres.json').read_text()) if r['arm']=='40' and r['value']]
        fn = replay
    with ProcessPoolExecutor(int(os.environ.get('NCPU','7'))) as pool:
        rows = list(pool.map(fn,jobs))
    save(ROOT/(name+'.json'),rows)
    print(name,len(jobs),{k:sum(r[k] for r in rows) for k,v in rows[0].items()
        if isinstance(v,bool) or k in ('common','ticks')},flush=True)


if __name__=='__main__':
    for name in sys.argv[1:]:
        check(name)
