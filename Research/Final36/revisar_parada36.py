"""Diagnóstico posterior en las mismas manos de la prueba de parada. No cambia ninguna política."""
from concurrent.futures import ProcessPoolExecutor
from collections import defaultdict
import json
import os
import numpy as np
import torch
from observar36 import ROOT,decode,observe
from inferir36 import score
from politica36 import load,decision,strict
from datos33 import save


def one(job):
    torch.set_num_threads(1)
    r,t=job
    t0=r['start']
    path=ROOT/'serie/clips'/(r['key']+'.mp4')
    ts,im,precise=decode(path)
    points={'mas3':t0+t+3.,'mas7':t0+t+7.}
    if 'instante_video_s' in r:
        points['segunda']=r['instante_video_s']+2.
    checks={}
    for k,cut in points.items():
        out=dict(available=bool(cut<=ts[-1]+.001),read=False)
        if out['available']:
            n=np.searchsorted(ts,cut,side='right')
            _,x=observe(ts[:n],im[:n],precise[:n])
            if x is not None:
                q={name:float(a[0]) for name,a in score(x[None]).items()}
                y=decision(q,load())
                if 'final' in y:
                    out.update(read=True,value=y['final'],confirmed=strict(q,y))
                    if k=='segunda':
                        out['same']=bool(out['confirmed'] and abs(y['final']-r['t90_s'])<=.25)
        checks[k]=out
    return r,checks


def run():
    data=list(map(json.loads,(ROOT/'secuencia.jsonl').read_text().splitlines()))
    times={r['seed']:r['T99'] for r in data if r['T']}
    with ProcessPoolExecutor(int(os.getenv('NCPU','6'))) as pool:
        rows=list(pool.map(one,[(r,times[r['seed']]) for r in data]))
    summary={}
    for k in ('mas3','mas7'):
        pairs=[(r,q[k]) for r,q in rows if q[k]['available']]
        pos=[(r,y) for r,y in pairs if r['T']]
        neg=[y for r,y in pairs if not r['T']]
        e=[abs(y['value']-r['T']) for r,y in pos if y['read']]
        summary[k]=dict(n=len(pos),read=len(e),hits=sum(v<.5 for v in e),
                        mae=float(np.mean(e)) if e else None,controls=len(neg),fp=sum(y['read'] for y in neg))
    follow=[(r,q['segunda']) for r,q in rows if r['T'] and 'segunda' in q]
    valid=[(r,y) for r,y in follow if y['available']]
    ok=[r for r,y in valid if y.get('same')]
    summary['mas2desdeAviso']=dict(n=len(follow),available=len(valid),consistent=len(ok),
                                  firstHit=sum(r['error']<.5 for r in ok),
                                  earlierThan99=sum(r['delay99']<0 for r in ok),
                                  earlyEligible=sum(r['delay99']<0 for r,_ in valid))
    save(ROOT/'revision.json',summary)
    print(summary)


if __name__=='__main__':
    run()
