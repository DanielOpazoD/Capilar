"""Diseño intra-mano de Fable, posterior a la réplica. Solo simulador en el Mac."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import os,time,json
import numpy as np
from scipy.optimize import brentq
import onda54 as sim
from banco60 import ROOT,pool_init,save
from candidato60 import visit,decide
from elegido60 import tag,SELECTED
from examen60 import isolated

WORK=ROOT/'cruzado'
SEEDS=range(1696001,1696025)
original=sim.fields

def shape(hand,r,t):
    _,j,w,_,_=original(hand,r,t)
    m=np.bincount(j,weights=w,minlength=13)
    delay=r['delay54']*np.arange(13)/12.
    kind=r['kind']
    def deficit(x,tau):
        v=np.maximum(0.,np.asarray(x)[...,None]-delay)/tau
        if kind=='doble':
            return .65*10.**(-v/.4)+.35*10.**(-v/2.)
        return 10.**(-v)
    goal=r['goal']
    if goal:
        tau=brentq(lambda b:float(deficit(goal,b)@m)-.10,.01,50.)
        assert abs(float(deficit(goal,tau)@m)-.10)<1.e-7
        y=deficit(t,tau)
    else:
        y=np.zeros((len(t),13)) if kind=='nulo' else .11+.89*deficit(t,2.)
    d=y@m
    if goal:
        assert abs(d[np.argmin(abs(t-goal))]-.10)<1.e-6
    elif kind=='parcial':
        assert d.min()>.10
    return y,j,w,d,goal

def experiment(job):
    seed,kind,goal=job
    identity=f'{seed}/{kind}/{goal}'
    key=sha256(identity.encode()).hexdigest()[:24]
    with patch.dict(sim.prev.old.BANK,cruce=(WORK,SEEDS)):
        sample=list(sim.series('cruce',seed))[2+seed%2]
    hand,_,spot,axis=sim.geometry(sample,0.)
    cfg=dict(sample,key=key,kind=kind,goal=goal,delay54=.35,direction=seed%13/13.*2*np.pi,
            tau54=2.,shape54=1.,wave=True,spot_xy=spot.tolist(),axis_xy=axis.tolist())
    cam=sim.CameraMotion(cfg)
    with TemporaryDirectory(dir=WORK) as tmp:
        with patch.object(sim,'fields',shape):
            record=sim.render(hand,cfg,Path(tmp),cam)
        assert cam.n==10*cfg['fps']
        args=visit(Path(tmp)/(key+'.mp4'))
    pairs={}
    for arm in ('59',SELECTED):
        e,d=decide(*args,arm)
        item=isolated(e,record)
        pairs[arm]=dict(valid=item['ok'],hit=item['hit'],false=item['fp'],early=item['early'],
                         time=e['t90'] if e else None,why=d['why'])
    return dict(seed=seed,kind=kind,goal=goal,spec=bool(record['spec']),glove=bool(hand.glove),
                sha=record['sha256'],key=key,arms=pairs)

def stats(rows,k):
    yes=[r for r in rows if r['goal']]
    good=[r for r in yes if r['arms'][k]['valid']]
    err=[abs(r['arms'][k]['time']-r['goal']) for r in good]
    return dict(n=len(rows),yes=len(yes),valid=len(good),hit=sum(s<.50 for s in err),
                mae=float(np.mean(err)) if err else None,constant=sum(r['goal']==5 for r in good),
                fp=sum(r['arms'][k]['false'] for r in rows),early=sum(r['arms'][k]['early'] for r in rows),
                spread=float(np.std([r['arms'][k]['time'] for r in good],ddof=1)) if len(good)>1 else None)

def report(rows,k):
    res=dict(overall=stats(rows,k),groups={})
    for kind in ['simple','doble']:
        a=[r for r in rows if r['kind']==kind]
        slopes=[]
        for seed in SEEDS:
            u=[r for r in a if r['seed']==seed and r['arms'][k]['valid']]
            if len(u)>=3:
                slopes.append(float(np.polyfit([r['goal'] for r in u],[r['arms'][k]['time'] for r in u],1)[0]))
        res['groups'][kind]=dict(total=stats(a,k),slopes=slopes,
          slope_median=float(np.median(slopes)) if slopes else None,
          per_T90=[stats([r for r in a if r['goal']==i],k) for i in range(1,10)])
    return res
def main():
    WORK.mkdir(exist_ok=True)
    h=tag()
    tasks=[(seed,kind,t) for seed in SEEDS for kind in ['simple','doble','nulo','parcial']
           for t in (range(1,10) if kind in ('simple','doble') else [None])]
    assert len(tasks)==480
    start=time.monotonic()
    out=[]
    with ProcessPoolExecutor(int(os.getenv('NCPU','10')),initializer=pool_init) as pool:
        for i,d in enumerate(pool.map(experiment,tasks)):
            out.append(d)
            if i%20==19:
                print(i+1,round(time.monotonic()-start,1),flush=True)
    assert tag()==h and len(set(r['sha'] for r in out))==480
    save(WORK/'rows.json',out)
    data={k:report(out,k) for k in ['59',SELECTED]}
    data.update(seal=h,seconds=time.monotonic()-start,
      newfalse=sum(q['arms'][SELECTED]['false'] and not q['arms']['59']['false'] for q in out))
    save(Path(__file__).with_name('Cruzado.json'),data)
    print([data[k]['overall'] for k in ('59',SELECTED)],data['newfalse'])
if __name__=='__main__':
    main()
