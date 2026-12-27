"""Diagnóstico posterior al examen. Perturbar una única escena sin modificar ninguna regla."""
from concurrent.futures import ProcessPoolExecutor
from itertools import product
import json
import os
import time
import numpy as np
import torch
from banco41 import Video,ROOT,curve
from gemelos41 import decode_checked,coordinates,grid
from cromatico41 import latest
from analizarS41 import inspect,initial_frame,config
from registros41 import bank
from observar39 import save


def spec():
    failed = [e for e in json.loads((ROOT/'cierresS.json').read_text())
              if e['arm']=='41S' and e['false']]
    assert len(failed)==1 and failed[0]['kind']=='incompleto'
    row = failed[0]
    rows = json.loads((ROOT/row['bank']/(str(row['group'])+'.json')).read_text())
    return next(r for r in rows if r['key']==row['key'])


def render(job):
    torch.set_num_threads(1)
    base = ROOT/'diagnostico'
    sweep,spot,gain,motion,noise = job
    ref = spec()
    name = ''.join(map(str,job))
    dest = base/(name+'.json')
    if dest.exists():
        return json.loads(dest.read_text())
    r = dict(ref,key=name,noise=ref['noise']+noise)
    for apply,keys in [(sweep,['sweep']),(spot,['spot']),(gain,['wb','pulse','flicker']),(motion,['move'])]:
        if not apply:
            for key in keys:
                r[key] = 0.
    made = Video(r).render(r,base/'clips')
    if name=='11110':
        assert made['sha256']==ref['sha256']
    visits = inspect(*decode_checked(base,made),initial_frame(base/'clips'/(name+'.mp4')),cfg=config())
    e = visits[-1]['event']
    out = dict(sweep=sweep,spot=spot,gain=gain,motion=motion,noise=noise,
               issue=e['at'] if e else None,track=sum(int(v['observed']) for v in visits))
    save(dest,out)
    return out


def optical():
    # El mismo movimiento, con y sin déficit, sobre la trayectoria original del falso positivo.
    r = spec()
    base = ROOT/'diagnostico'
    null = dict(r,key='referencia',amp=0.)
    c = Video(null).render(null,base/'clips')
    t,im,raw = decode_checked(ROOT/'pausa',r)
    tc,_,other = decode_checked(base,c)
    np.testing.assert_array_equal(t,tc)
    seq = next(seq for s,seq,*_ in bank('pausa') if s['key']==r['key'])
    story = []
    for x in seq:
        if 'net' not in x:
            continue
        tick = x['m']['tick']
        n = np.searchsorted(t,tick+1.e-7,side='right')
        track = coordinates(t,im,n)
        observed = latest(grid(t,raw,n,track))
        color = latest(grid(t,other,n,track))
        z = x['color']
        assert abs(observed-z['observed'])<1.e-6
        story.append(dict(tick=tick,actual=float(curve(tick-r['start'],r)),modeled=z['debt'],
                          prior=x['net']['debt'],observed=observed,truth=color,estimate=z['limit'],
                          radius=config()['optical']['factor']*z['optical_sd'],
                          compatible=abs(x['rest'])/x['light']['exc'] if x['rest'] is not None and
                          x['light']['exc']>.04 else None,eligible=bool(x.get('baseline'))))
    return dict(start=r['start'],floor=r['floor'],since=r['pause']+r['start'],story=story)


if __name__=='__main__':
    torch.set_num_threads(1)
    (ROOT/'diagnostico'/'clips').mkdir(exist_ok=True,parents=True)
    jobs = list(product((1,0),(1,0),(1,0),(1,0),range(3)))
    records = []
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.environ.get('NCPU','6'))) as pool:
        for j,row in enumerate(pool.map(render,jobs),1):
            records.append(row)
            if j%8==0:
                print(j,round(time.monotonic()-start,1),flush=True)
    out = dict(optical(),variants=records)
    save(ROOT/'causa.json',out)
    for name in ('sweep','spot','gain','motion','noise'):
        print(name,[sum(bool(v['issue']) for v in records if v[name]==i)
                    for i in range(3 if name=='noise' else 2)])
