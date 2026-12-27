"""Réplica separada. Comparar predictores en idénticos instantes observables."""
import json
from hashlib import sha256
from collections import defaultdict
from pathlib import Path
import numpy as np
from futuro46 import SEEDS,FUTURE
from horizonte46 import FILE,infer,load_track,signal,paths
from neurona46 import infer as neural
from banco46 import save
from politica46 import prospective
from resumen46 import mean,median
ARMS = ['horario','optico','red']

def predict(z,w):
    s = signal(z)
    pts = paths(s,range(7,30))
    a = infer(s,pts,w)
    n = neural(pts)
    first = {}
    forecast = prospective(n,s['m'] if s else None)
    for at,b in sorted(a.items()):
        for k in ARMS[:2]:
            q = b[k]
            if (k not in first and 1.<=q['lead']<=5. and q['never']<.40 and q['risk']>.27):
                first[k] = dict(at=at,t90=q['t90'])
        b['red'] = dict(t90=n[at][6],lead=-n[at][0])
    if forecast:
        first['red'] = dict(at=forecast['at'],t90=forecast['prediction'])
    return a,first

def score(items):
    before = defaultdict(list)
    brier = []
    alerts = {k:[] for k in ARMS}
    valid = 0
    for r,pts,first in items:
        t = r['T']
        end = t+r['start'] if t else None
        valid += int(end is not None)
        if pts:
            brier.append([np.mean([(s[k]['risk']-float(end is not None and at<end<=at+5.))**2
                           for at,s in pts.items()]) for k in ARMS[:2]])
        if t:
            for d in (1,3,5):
                tick = int(np.floor(end-d+1.e-7))
                u = pts.get(tick)
                if u:
                    before[d].append([abs(u[k]['t90']-t) for k in ARMS])
        for k,v in first.items():
            alerts[k].append((end-v['at'] if t else None,abs(v['t90']-t) if t else None))
    res = {}
    for k,p in alerts.items():
        prior = [(a,b) for a,b in p if a is not None and a>0.]
        res[k] = dict(issued=len(p),before=len(prior),after=sum(a is not None and a<=0 for a,b in p),
                 false=sum(a is None for a,b in p),hit=sum(b<.5 for a,b in prior),
                 median=median([a for a,b in prior]),mae=mean([b for a,b in prior]))
    out = {}
    for d in (1,3,5):
        if before[d]:
            errors = np.asarray(before[d])
            diff = errors[:,1]-errors[:,0]
            rng = np.random.default_rng(4686)
            ci = np.percentile(rng.choice(diff,(5000,len(diff))).mean(1),[2.5,97.5])
            out[d] = dict(n=len(errors),mae=errors.mean(0).tolist(),hit=(errors<.5).sum(0).tolist(),
                          diff=float(diff.mean()),ci=ci.tolist())
    return dict(n=len(items),valid=valid,evaluable=len(brier),brier=np.mean(brier,0).tolist() if brier else [],
                alarms=res,horizons=out)

def run():
    for row in Path(__file__).with_name('futuro.sha256').read_text().splitlines():
        sha,name = row.split()
        p = FILE if name==FILE.name else Path(__file__).with_name(name)
        assert sha256(p.read_bytes()).hexdigest()==sha
    items = []
    with np.load(FILE,allow_pickle=False) as f:
        w = dict(f)
    for seed in SEEDS:
        r = json.loads((FUTURE/f'{seed}.json').read_text())
        z = load_track(FUTURE/(r['key']+'.npz'))
        pts,first = predict(z,w)
        items.append((r,pts,first))
    assert len({r['seed'] for r,_,_ in items})==len(SEEDS)
    save(FUTURE/'detalles.json',items)
    out = {'todos':score(items)}
    for k in ('normal','retoma','parcial','control'):
        out[k] = score([v for v in items if v[0]['group']==k])
    for low in (2.,6.,10.,14.,18.,21.):
        out[str(low)] = score([v for v in items if v[0]['band'][0]==low])
    save(FUTURE/'resumen.json',out)

if __name__=='__main__':
    run()
