"""Estimar cuánto se desplaza el cruce al reducir la escala temporal, solo en vistas locales."""
from concurrent.futures import ProcessPoolExecutor
import os
import sys
import time
import json
import numpy as np
import torch
from replica39 import frames as test_frames
from banco39 import frames as dev_frames
from extraer39 import series,folder
from observar39 import save
from prefijos39 import ROOT
from observar38 import decode,observe
from inferir37 import initial_frame
from inferir38 import clocks,change_speed
from inferir36 import score
from medirB39 import reading
from senales39 import optical
from modelo39 import predict


def plausible(row):
    q = row.get('q')
    return bool(q and (row['ref'].get('38c') or (q['signal']>3. and q['witness']>1.5 and
                q['glareBody']<.085 and q['passed']>-.5 and q['crossed']>-.5)))


def enrich(row,x,rest):
    if not plausible(row):
        return
    q = row['q']
    v = row.get('v') or clocks(x[None])[0]
    f = score(change_speed(x[None],.56)[:,:106])
    v['f56'] = float((f['time'][0]+f['history'][0])*.5/.56)
    obs = {**q,**optical(x,row['meta'],rest),**v}
    row['extra'] = {**obs,**predict([obs])[0], 'stage56':float(f['passed'][0]),
                    'conf56':float(f['crossed'][0]),'sd56':float(f['std'][0])/.56}


def worker(job):
    bank,key = job
    torch.set_num_threads(1)
    dest = ROOT/bank/'escalas'/(key+'.json')
    if dest.exists():
        return
    cache = ROOT/bank/'scores'/(key+'.json')
    start = time.monotonic()
    while not cache.is_file():
        if time.monotonic()-start>1350:
            raise TimeoutError(cache)
        time.sleep(1.)
    hist = json.loads(cache.read_text())['history']
    selected = [r for r in hist if plausible(r)]
    result = []
    if selected:
        base = ROOT/bank/'clips' if bank in ('replica','estres') else folder(bank)
        path = base/(key+'.mp4')
        t,im,precise = decode(path)
        rest = initial_frame(path)
        for row in hist:
            result.append(row)
            if not plausible(row):
                continue
            tick = row['meta']['tick']
            for at in (tick,tick+1):
                if at>39 or at>t[-1]+1.e-7:
                    continue
                n = np.searchsorted(t,at+1.e-7,side='right')
                m,x = observe(t[:n],im[:n],precise[:n])
                if at==tick:
                    assert dict(m,tick=at)==row['meta']
                    enrich(row,x,rest)
                else:
                    other = reading(dict(m,tick=at),x,rest)
                    enrich(other,x,rest)
                    result.append(other)
    save(dest,result)


if __name__=='__main__':
    with ProcessPoolExecutor(int(os.getenv('NCPU','4'))) as pool:
        for bank in sys.argv[1:]:
            (ROOT/bank/'escalas').mkdir(exist_ok=True)
            first = time.monotonic()
            frames = dev_frames if bank in ('ajuste','riesgo') else test_frames
            jobs = [(bank,s['key']) for s in frames(bank)]
            for i,_ in enumerate(pool.map(worker,jobs),1):
                if i%40==0 or i==len(jobs):
                    print(bank,i,len(jobs),round(time.monotonic()-first,2),flush=True)
