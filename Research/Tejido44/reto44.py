"""Estabilidad al variar el prefijo, la falange o la pose del ancla."""
from concurrent.futures import ProcessPoolExecutor
from itertools import product
import json
import os
import numpy as np
import torch
from banco44 import ROOT,save
from banco43 import decode
from registro44 import read_patch
from estable44 import load
from comparar44 import prior
from consistencia44 import gates
from examen44 import score
from politica44 import config,timeline
from ventanas44 import windows,packet,read
from espacial44 import thin
from functools import lru_cache

settings = lru_cache(None)(config)


def crop(z,n):
    return {k:(v[:n] if k in ('at','delta','spread','support','rgb') else v) for k,v in z.items()}


def sample(r):
    torch.set_num_threads(1)
    bank = r['bank']
    z = load(bank,r)
    packet0 = packet(z)
    win = read(bank,r)
    if not packet0 or not win:
        return {}
    m = z['m']
    tick = m['at']+1
    n = np.searchsorted(z['at'],tick+1.e-7,side='right')
    earlier = packet(crop(z,n))
    result = {}
    if earlier:
        mask = earlier['mask']>0
        result['prefix'] = float(np.max(abs(earlier['f'][mask]-packet0['f'][mask])))
    if not win['clock']:
        return result
    seq = prior(bank,r)
    end = z['at'][-1]
    ref = r['predictions']['44']
    e = ref['value']
    def simulate(alt):
        p = packet(alt)
        clock = windows(p,end)
        obs = score(r,timeline(seq,clock,gates(alt,end),settings()))
        delta = []
        if clock:
            for k,f in clock['clock'].items():
                if k in win['clock']:
                    delta.append(abs(f['d']-win['clock'][k]['d']))
        event = obs['value']
        return dict(added=obs['fp'] and not ref['fp'],lost=ref['ok'] and not obs['ok'],
                    new=obs['ok'] and not ref['ok'],fp=obs['fp'],diff=max(delta) if delta else None,
                    value=event['t90'] if event else None,
                    gap=abs(event['t90']-e['t90']) if e and event else None)
    # Solo se perturban las entradas del reloj nuevo y su veto.
    # El lector heredado conserva las observaciones del MP4 original.
    a = z['at']-m['onset']
    rgb = z['rgb'].copy()
    rgb[:,50:86,1] *= np.exp(-np.clip(.06*(a-1.5),0.,.12))[:,None]
    result['shaft'] = simulate(dict(z,rgb=rgb))
    result['hidden'] = simulate(dict(z,support=z['support']*(a>=.8)))
    if e and e['branch']=='rápido':
        # Releer desde el plano de imagen, no deformar valores de color ya muestreados.
        t,_,im = decode(ROOT/bank/'clips'/(r['key']+'.mp4'))
        idx = np.searchsorted(t,z['at']-1.e-7)
        pos = (m['origin']+z['delta']).astype('f')
        results = []
        for dx,dy,roll in product((-.10,.10),(-.10,.10),(-3.,3.)):
            pose = list(m['pose'])
            pose[2] += roll
            shifted = pos+np.array([dx,dy],'f')*m['radius']
            mesh = dict(pose=pose,tip=[0.,0.,m['radius']])
            rgb = read_patch(im[idx],shifted,mesh).astype('f')/255.
            # Solo el canal de reloj. Para esta perturbación se conserva el reposo original.
            results.append(simulate(dict(z,rgb=rgb)))
        result['pose'] = results
    return result


def aggregate(rows):
    def summarize(data):
        return dict(tests=len(data),**{k:sum(r[k] for r in data) for k in ('added','lost','new','fp')},
                    clock=thin([r['gap'] for r in data if r['gap'] is not None]),
                    level=thin([r['diff'] for r in data if r['diff'] is not None]),
                    over3=sum(r['diff'] is not None and r['diff']>.03 for r in data))
    prefix = [r['prefix'] for r in rows if 'prefix' in r]
    return dict(prefix=dict(n=len(prefix),worst=max(prefix,default=None)),
         shaft=summarize([r['shaft'] for r in rows if 'shaft' in r]),
         hidden=summarize([r['hidden'] for r in rows if 'hidden' in r]),
         pose=summarize([x for r in rows for x in r.get('pose',[])]))


if __name__=='__main__':
    rows = json.loads((ROOT/'cierres.json').read_text())
    with ProcessPoolExecutor(int(os.getenv('NCPU','4'))) as pool:
        out = aggregate(list(pool.map(sample,rows)))
    print(out)
    save(ROOT/'reto.json',out)
