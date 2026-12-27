"""Segunda lectura experimental en los mismos 10 segundos y sobre una sola toma."""
from functools import lru_cache
from pathlib import Path
import argparse,json
import numpy as np
import torch
from banco47 import decode,initial_frame,read
from analizar47 import measure,matches
from motor49 import decide
from malla50 import build
from rasgos50 import compute
from sondas50 import summarize,load

VIEWS = (7,8,9,12,13,14)

@lru_cache(None)
def models():
    return load()

def propose(old,reason,score,at,onset,has,t,sd,scores,meta):
    if old and old['at']<=at+1.e-7:
        return old
    if not has or reason!='recuperación ambigua' or score<.98 or min(scores)<.90:
        return old
    clocks = t[list(VIEWS)]
    age = float(np.median(clocks))
    if sd[14]>=1.45 or np.std(clocks)>=.30 or not 0.<age<=at-onset<=10.+1.e-7:
        return old
    return dict(at=float(at),onset=float(onset),instant=float(onset)+age,
                contact=meta['contact'],radius=meta['radius'],t90=age,branch='densidad 50',
                spread=float(np.std(clocks)),interval=float(sd[14]))

def run(path):
    t,im,raw = decode(path)
    first = initial_frame(path)
    z = read(t,im,raw,first) if t[-1]>=7. else None
    n = len(t) if not z else np.searchsorted(t,z['m']['onset']+10.+1.e-7,side='right')
    old = measure(t[:n],im[:n],raw[:n],first)[0]['47']
    events,h = decide(old,z)
    e = events['49']
    if not z or h['motivo']!='recuperación ambigua' or h.get('indice',0.)<.98:
        return e
    obs = build(path,z)
    if obs is None:
        return e
    d = compute(z,obs)
    p = summarize({k:d[k][None] for k in ('x','g')},models())
    return propose(e,h['motivo'],h['indice'],d['at'],d['onset'],d['has'],
               p['t'][0],p['sd'][0],p['scores'][0],z['m'])

if __name__=='__main__':
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('video',type=Path)
    torch.set_num_threads(1)
    e = run(args.parse_args().video)
    print(json.dumps(dict(uso='Solo investigación',t90_s=e['t90'] if e else None,
               via=e['branch'] if e else 'Sin confirmación'),ensure_ascii=False,allow_nan=False))
