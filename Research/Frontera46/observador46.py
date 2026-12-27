"""Experimento perceptivo aparte. Las claves permanecen fuera de la interfaz hasta terminar."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from unittest.mock import patch
import json
import numpy as np
from scipy.optimize import brentq
from banco46 import SERIES,OUT,ROOT,Pair,trials,curve,baseline,save

SOURCE = range(1463001,1463031)
EXTRA = [.30,.22,.16,.13,.08,.05]
DEST = OUT/'estimulos'
# Un caso por mano. Los controles incluyen ausencia de cambio, pausas y detenciones.
GROUPS = ['normal']*12+['retoma']*3+['parcial']*4+['frontera']*3+['control']*2+['parcial']*6

def prepare(i):
    seed = SOURCE[i]
    with patch.dict(SERIES,limite=SOURCE):
        r = next(trials('limite',seed))
    kind = GROUPS[i]
    t = (1.35,2.3,3.7,5.4,8.,12.)[i%6]
    r.update(group=kind,duration=t,ramp=0.,delay=3.,level=.1 if kind=='frontera' else .11,
             key=sha256(f'percepcion-46-{seed}'.encode()).hexdigest()[:15])
    if i>=24:
        t = 4.0
        r.update(duration=t,level=EXTRA[i-24])
    r['stop'] = t if kind=='frontera' else float(brentq(lambda x:float(baseline(x,r))-r['level'],0,10*t))
    r['T'] = dict(normal=t,frontera=t,retoma=t+3.).get(kind)
    if r['level']<.1:
        r.update(T=t,group='frontera')
        kind = 'frontera'
    r['length'] = (21. if t>6 else 15.)-r['start']
    scene = Pair(r)
    # Misma definición de retiro y misma cámara del piloto, sin presentar la región ni el objetivo.
    item = scene.render(r,DEST)
    fps = r['fps']
    frame = np.arange(round(r['start']*fps)+round(r['length']*fps))/fps-r['start']
    a = np.atleast_1d(curve(frame,r))
    p = [None if u<0 or kind=='control' else round(100*(1.-float(z)),3)
         for u,z in zip(frame,a,strict=True)]
    if r['T']:
        assert abs(curve(r['T'],r)-.1)<1e-7
    return dict(id=r['key'],group=kind,start=r['start'],t90=r['T'],fps=fps,values=p,
                plateau=round(100*(1.-r['level'])) if kind in ('frontera','parcial') else None,glove=bool(item['glove']),n=item['n'],sha256=item['sha256'])

def order(entries):
    g = np.random.default_rng(4670)
    repeats = [0,3,5,12,16,20]
    a = list(map(int,g.permutation(repeats+[1,7,10,13,18,22,24,27,28])))
    b = list(map(int,g.permutation([i for i in range(len(entries)) if i not in a])))
    c = list(map(int,g.permutation(repeats)))
    return [entries[i]['id'] for i in a+b+c]

def build(entries):
    from pathlib import Path
    html = Path(__file__).with_name('prueba46.html').read_text()
    data = dict(order=order(entries),key={r['id']:r for r in entries})
    (OUT/'Prueba-humana.html').write_text(html.replace('/*DATA*/null',json.dumps(data,separators=(',',':'))))

if __name__=='__main__':
    DEST.mkdir(exist_ok=True,parents=True)
    with ProcessPoolExecutor(5) as pool:
        rows = list(pool.map(prepare,range(len(SOURCE))))
    save(ROOT/'observador.json',rows)
    build(rows)
