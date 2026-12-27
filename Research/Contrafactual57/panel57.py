"""Ilustrar la prueba pareada sin introducir el gemelo en la predicción."""
from collections import defaultdict
from hashlib import sha256
from base64 import b64encode
import json
import numpy as np
from banco57 import ROOT,HERE,OUT,BANK,files,pool_init
from examen57 import results,sealed
from banco45 import load_track
from huella47 import grid
from muestras56 import shot
from pares57 import clean
from espectro57 import target
from reconstruir57 import reconstruct

def item(r,q,coef):
    path,track = files(BANK[r['bank']][0],r)
    raw = path.read_bytes()
    assert r['sha256']==sha256(raw).hexdigest()
    z = load_track(track)
    coords = grid(z['m'],np.zeros(2))[:25]
    ix = (z['at']>=r['start'])&(z['at']<=r['start']+10.)&np.isfinite(z['delta']).all(1)
    motion = np.c_[z['at'][ix]-r['start'],z['delta'][ix]].round(4).tolist()
    pred = r['predictions']
    def time(k):
        e = pred[k]['value']
        return e['t90'] if e else None
    e = pred['57']['value']
    out = dict(file='data:video/mp4;base64,'+b64encode(raw).decode(),start=r['start'],fps=r['fps'],
               key=r['key'][:8],seed=r['seed'],t90=r['T'],prev=time('56'),next=time('57'),
               at=e['at']-r['start'] if e else None,fp=pred['57']['fp'],err=pred['57']['error'],
               grid=coords.round(4).tolist(),motion=motion,peak=r['peak56'],slot=r['slot'],
               double=r.get('double57',False),glove=r['glove'],n=r['n'])
    if not r['spec']:
        return out
    at,a,b = shot(z,None)
    v = reconstruct(a[None],b[None])
    ref = clean((0,files(BANK[r['bank']][0],q)[1],z['m']['onset'],at))[1]
    t = b[:,0]+z['m']['onset']-r['start']
    v['ref'] = target(ref[None])
    def lines(x):
        return np.c_[x.mean(1),x].T.round(4).tolist()
    out.update(t=t.tolist(),band=(coef*(.85+v['sd'][0].mean(1))).tolist(),
               **{k:lines(v[k][0]) for k in ('raw','clean','ref')})
    return out

def choose(name,h):
    rows = results(name,h)
    groups = defaultdict(dict)
    for r in rows:
        groups[r['seed']][r['slot']] = r
    maps = json.loads((ROOT/f'parejas-{name}.json').read_text())['pairs']
    pairs = {r['key']:r for r in maps}
    full = [g for g in groups.values() if all(g[j]['key'] in pairs for j in (1,2,3))]
    return [(g,j,pairs[g[j]['key']]) for g in full for j in (1,2,3)]

def build():
    pool_init()
    h = sealed()
    coef = json.loads((HERE/'banda57.json').read_text())['multiplier']
    vals = []
    items = choose('luz',h)
    more = choose('doble',h)
    def delta(u):
        g,j,_ = u
        p = g[j]['predictions']
        a,b = p['56']['error'],p['57']['error']
        return a-b if a is not None and b is not None else 0.
    def scene(pool,feature,title):
        g,j,v = max((u for u in pool if all(w['items'][0]['seed']!=u[0][0]['seed'] for w in vals)),key=feature)
        data = [item(g[k],g[0],coef) for k in range(4)]
        assert abs(v['clean'][0]-abs(np.array(data[j]['clean'][1:])-np.array(data[j]['ref'][1:])).mean())<.001
        vals.append(dict(title=title,mode=j-1,items=data))
        print(title,g[0]['seed'],j,delta((g,j,v)),v['raw'][0],v['clean'][0])
    scene(items,delta,'Mejora del T90')
    scene(items,lambda u:-delta(u),'Error del reloj')
    scene(items,lambda u:u[2]['raw'][0]-u[2]['clean'][0],'Reflejo intenso')
    scene(more,lambda u:u[2]['clean'][0],'Doble destello')
    scene(items+more,lambda u:u[2]['clean'][0]-u[2]['raw'][0],'Límite de la corrección')
    page = (HERE/'Explorar.html').read_text()
    assert page.count('/*ESCENAS*/')==1
    (OUT/'Explorar.html').write_text(page.replace('/*ESCENAS*/',json.dumps(vals,separators=(',',':'),allow_nan=False)))

if __name__=='__main__':
    build()
