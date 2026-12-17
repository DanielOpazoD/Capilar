"""Intervención cruzada sobre la dirección del reflejo. Hipótesis de la revisión técnica."""
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch
from pathlib import Path
from hashlib import sha256
import time,os,json
import numpy as np
import onda54
from frentes55 import fingerprint
from banco55 import HERE,ROOT,BANK,verify,pool_init,save
from replica55 import IDS
from medir_ondas55 import interval
from resumen55 import dump

PEOPLE = range(1567001,1567065)
DIR = ROOT/'sentido'
LEVELS = ['paralelo','opuesto','perpendicular','fijo']

def job(seed):
    dest = DIR/f'{seed}.json'
    if dest.exists():
        return
    with patch.dict(onda54.prev.old.BANK,sentido=(DIR,PEOPLE)):
        template = list(onda54.series('sentido',seed))[3]
    rng = np.random.default_rng([seed,55278])
    theta = rng.uniform(-np.pi,np.pi)
    hand,_,spot,axis = onda54.geometry(template,0.)
    r = dict(template,delay54=1.5,direction=float(theta),spot_xy=spot.tolist(),axis_xy=axis.tolist(),
        tau54=float(rng.uniform(1.6,7.5)),shape54=float(rng.uniform(.8,1.8)))
    original = hand.light
    def directed(a,t,w):
        idx,x,y,_,_ = original(a,t,w)
        u = np.clip((t-2.7)/2.,-1.,1.)
        bright = (t>=0)*a['sweep']*np.exp(-.5*((t-2.7)/1.15)**2)
        angle = theta+[0.,np.pi,.5*np.pi,0.][a['order']]
        velocity = np.array([np.cos(angle),np.sin(angle)])*(0. if a['order']==3 else 7.)
        return idx,x,y,bright.astype('f'),(u[:,None]*velocity).astype('f')
    items = []
    for j,label in enumerate(LEVELS):
        for wave in (False,True):
            key = sha256(f'sentido/{seed}/{j}/{wave}'.encode()).hexdigest()[:24]
            data = dict(r,wave=wave,key=key,order=j)
            cam = onda54.CameraMotion(data)
            with patch.object(hand,'light',directed):
                out = onda54.render(hand,data,DIR/'clips',cam)
            path = DIR/'clips'/(key+'.mp4')
            t,im,raw = onda54.decode(path)
            z = onda54.read(t,im,raw,onda54.initial_frame(path))
            items.append(dict(hand=seed,angle=float(theta),wave=wave,light=label,T=out['T'],key=key,
                    sha256=sha256(path.read_bytes()).hexdigest(),measure=fingerprint(z)))
    assert np.ptp([r['T'] for r in items])<1.e-7
    save(dest,items)

def report():
    blocks = [json.loads((DIR/f'{i}.json').read_text()) for i in PEOPLE]
    def uptake(r,k):
        angle = r['angle']
        return float(np.array(r['measure'][k])@[np.cos(angle),np.sin(angle)])
    stats = dict(manos=len(blocks),videos=sum(map(len,blocks)),mapas=sum(bool(r['measure']) for a in blocks for r in a))
    for j,label in enumerate(LEVELS):
        rows = []
        for a in blocks:
            x,y = a[j*2:j*2+2]
            u,v = x['measure'],y['measure']
            if not u or not v:
                continue
            diff = abs(v['amplitud']-u['amplitud'])/max(2.,.5*(u['amplitud']+v['amplitud']))
            rows.append(dict(hand=x['hand'],acierto=np.linalg.norm(u['vecinos'])<np.linalg.norm(v['vecinos']),
               direccion=uptake(y,'vecinos')>0.,similar=diff<.05 and min(v['amplitud'],u['amplitud'])>=2.,
               amplitud=diff))
        stats[label] = dict(orden=interval(rows,'acierto'),signo=interval(rows,'direccion'),
                     similar=interval([r for r in rows if r['similar']],'acierto'),dif=interval(rows,'amplitud'))
    for j,label in enumerate(('uniforme','onda')):
        for k in ('vecinos','plano'):
            rows = []
            for a in blocks:
                x,y = a[j],a[2+j]
                if not (x['measure'] and y['measure']):
                    continue
                one,two = uptake(x,k),uptake(y,k)
                rows.append(dict(hand=x['hand'],delta=one-two,paralelo=one>0.,opuesto=two>0.,
                    sigue=one>0. and two<0.,inverso=one<0. and two>0.))
            stats[label+'_'+k] = {a:interval(rows,a) for a in ['delta','paralelo','opuesto','sigue','inverso']}
    dump('Direccion.json',stats)
    print(stats['mapas'],stats['onda_vecinos'],stats['uniforme_vecinos'],flush=True)

def main():
    with patch.dict(BANK,sentido=(DIR,PEOPLE),replica=(None,IDS)):
        verify()
    (DIR/'clips').mkdir(parents=True,exist_ok=True)
    h = sha256(Path(__file__).read_bytes()+(HERE/'Direccion.md').read_bytes()+(HERE/'codigo.sha256').read_bytes()).hexdigest()
    stamp = DIR/'sello'
    if not stamp.exists():
        stamp.write_text(h)
    assert stamp.read_text()==h
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','8')),initializer=pool_init) as pool:
        for j,_ in enumerate(pool.map(job,PEOPLE),1):
            if j%8==0:
                print(j,round(time.monotonic()-start,1),flush=True)
    report()
if __name__=='__main__':
    main()
