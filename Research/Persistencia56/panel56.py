"""Escenas simuladas emparejadas y datos de diagnóstico al cierre del video."""
from collections import defaultdict
from hashlib import sha256
from base64 import b64encode
import json,sys
import numpy as np
from banco56 import ROOT,HERE,OUT,BANK,files,onda54
from examen56 import results,sealed
from banco45 import load_track
from huella47 import grid
from optica56 import truth

def item(r,v,hand):
    path,track = files(BANK[r['bank']][0],r)
    raw = path.read_bytes()
    assert r['sha256']==sha256(raw).hexdigest()
    z = load_track(track)
    coords = grid(z['m'],np.zeros(2))[:25]
    ix = (z['at']>=r['start'])&(z['at']<=r['start']+10.)&np.isfinite(z['delta']).all(1)
    motion = np.c_[z['at'][ix]-r['start'],z['delta'][ix]].round(4).tolist()
    t = np.asarray(v['time'])+v['onset']-r['start']
    ref = truth(hand,r,t)
    pred = r['predictions']
    def time(k):
        e = pred[k]['value']
        return e['t90'] if e else None
    e = pred['56']['value']
    return dict(file='data:video/mp4;base64,'+b64encode(raw).decode(),start=r['start'],fps=r['fps'],
               key=r['key'][:8],seed=r['seed'],t=t.tolist(),t90=r['T'],prev=time('55'),next=time('56'),
               at=e['at']-r['start'] if e else None,fp=pred['56']['fp'],err=pred['56']['error'],
               ref=ref.tolist(),debt=v['memoria']['debt'],shine=v['memoria']['light'],
               grid=coords.round(4).tolist(),motion=motion,peak=r['peak56'],slot=r['slot'],
               level=r['remaining55'],glove=r['glove'],n=r['n'])

def choose(rows,maps):
    groups = defaultdict(dict)
    for r in rows:
        if r['key'] in maps:
            groups[r['seed']][r['slot']] = r
    full = [d for d in groups.values() if len(d)==8]
    paired = [d for d in full if all(d[j]['predictions']['56']['ok'] for j in [1,2])]
    def delta(d):
        return abs(d[1]['predictions']['56']['value']['t90']-d[2]['predictions']['56']['value']['t90'])
    stable = min(paired,key=lambda d:sum(d[j]['predictions']['56']['error'] for j in [1,2])+delta(d))
    bad = max([d for d in paired if d is not stable],key=delta)
    missing = next(d for d in full if d[0]['predictions']['56']['ok'] and not any(d[j]['predictions']['56']['value'] for j in (1,2)))
    option = []
    samples = [('Lecturas próximas',stable),('Efecto de la dirección',bad),('Pérdida de lectura',missing)]
    false = next((d for d in full if d[4]['predictions']['56']['fp']),None)
    if false:
        samples.append(('Falso por destello',false))
    for title,scene in samples:
        hand = onda54.geometry(scene[0],0.)[0]
        group = [item(scene[j],maps[scene[j]['key']],hand) for j in range(8)]
        option.append(dict(title=title,items=group))
        print(title,group[0]['seed'],group[0]['t90'],[v['next'] for v in group])
    return option

def build(k):
    maps = json.loads((ROOT/f'optica-{k}.json').read_text())
    vals = choose(results(k,'piloto' if k=='ensayo' else sealed()),maps)
    page = (HERE/'Explorar.html').read_text()
    assert page.count('/*ESCENAS*/')==1
    (OUT/'Explorar.html').write_text(page.replace('/*ESCENAS*/',json.dumps(vals,separators=(',',':'),allow_nan=False)))

if __name__=='__main__':
    build(sys.argv[1] if len(sys.argv)>1 else 'luz')
