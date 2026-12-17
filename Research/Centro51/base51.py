"""Reproducción del comparador congelado. No usa metadatos del simulador."""
from banco47 import decode,initial_frame,read
from analizar47 import measure
from motor49 import decide
from candidato50 import build,compute,summarize,models,propose
import numpy as np

def baseline(path,z,old):
    events,h = decide(old,z)
    e = events['49']
    if z and h['motivo']=='recuperación ambigua' and h.get('indice',0.)>=.98:
        obs = build(path,z)
        if obs is not None:
            d = compute(z,obs)
            p = summarize({k:d[k][None] for k in ('x','g')},models())
            e = propose(e,h['motivo'],h['indice'],d['at'],d['onset'],d['has'],
                     p['t'][0],p['sd'][0],p['scores'][0],z['m'])
    return e,h

def open_video(path):
    t,im,raw = decode(path)
    if len(t)<2:
        raise ValueError('Video insuficiente')
    rest = initial_frame(path)
    z = read(t,im,raw,rest) if t[-1]>=7. else None
    n = len(t) if not z else np.searchsorted(t,z['m']['onset']+10.+1.e-7,side='right')
    old = measure(t[:n],im[:n],raw[:n],rest)[0]['47']
    return z,baseline(path,z,old)
