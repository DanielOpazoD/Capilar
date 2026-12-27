"""Tres desenlaces sincronizados. Las curvas conocidas solo se muestran al terminar la evaluación."""
from hashlib import sha256
from collections import defaultdict
from base64 import b64encode
import numpy as np
import json
from examen58 import sealed,results
from banco58 import BANK,HERE,OUT,ROOT,files,pool_init
from frente58 import physical,onda54
from banco45 import load_track
from huella47 import grid
from muestras58 import extract
from campo58 import edges
from reconstruir57 import reconstruct

CASES = [(1597033,'Pausa al 84 %'),(1597006,'Falso al 89 %'),(1597055,'Tres dedos'),(1597029,'Sin lectura'),(1597002,'Reanudación difícil')]

def scene(r):
    path,track = files(BANK['final'][0],r)
    raw = path.read_bytes()
    assert sha256(raw).hexdigest()==r['sha256']
    z = load_track(track)
    a,b,rest,u = extract(z,None)
    assert np.any(rest)
    coords = grid(z['m'],np.zeros(2))[:25]
    ix = (z['at']>=r['start'])&(z['at']<=r['start']+10.)&np.isfinite(z['delta']).all(1)
    motion = np.c_[z['at'][ix]-r['start'],z['delta'][ix]]
    hand = onda54.geometry(r,0.)[0]
    t = np.linspace(0.,10.,201)
    truth = 100.*(1.-physical(hand,r,t)[3])
    assert (truth[-1]>=90.)==bool(r['T'])
    q = 100.*np.log((a.astype(float)/65535.).clip(.025,.98)/rest.clip(.025,.98))
    x = q[:,:25]-.5*(np.median(q[:,50:68],1)+np.median(q[:,68:86],1))[:,None]
    c = x[:,:,2]+.45*x[:,:,1]-1.45*x[:,:,0]
    rec = reconstruct(a[None],b[None])
    fixed = c+rec['clean'][0]-rec['raw'][0]
    p = r['predictions']['reloj']
    e = p['value']
    def arr(x):
        return np.asarray(x,dtype=float).round(4).tolist()
    return dict(video='data:video/mp4;base64,'+b64encode(raw).decode(),id=r['key'],fps=r['fps'],
        start=r['start'],grid=arr(coords),motion=arr(motion),age=arr(b[:,0]+u[0]-r['start']),
        exact=arr(truth),raw=arr(c),clean=arr(fixed),T=r['T'],at=e['at']-r['start'] if e else None,
        t90=e['t90'] if e else None,err=p['error'],fp=p['fp'],early=p['early'],hit=p['hit'])

def main():
    pool_init()
    rows = defaultdict(dict)
    for r in results('final',sealed()):
        rows[r['seed']][r['slot']] = r
    cases = []
    for key,label in CASES:
        a = rows[key][0]
        items = [scene(rows[key][i]) for i in range(6)]
        cases.append(dict(seed=key,label=label,items=items,stop=a['stop'],resume=a['resume'],
                 glove=a['glove'],fingers=a['n'],level=100*(1.-a['level'])))
        print(key,flush=True)
    page = (HERE/'Explorar.html').read_text()
    assert page.count('/*CASOS*/')==1
    (OUT/'Explorar.html').write_text(page.replace('/*CASOS*/',json.dumps(cases,separators=(',',':'),allow_nan=False)))

if __name__=='__main__':
    main()
