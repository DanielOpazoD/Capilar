"""Desenlaces definidos antes del examen. Las dos lecturas de cada mano van juntas."""
from collections import defaultdict
import json
import numpy as np
from banco46 import ROOT,SERIES,save
from analizar46 import ARMS
from neurona46 import model

def median(a):
    return float(np.median(a)) if len(a) else None

def mean(a):
    return float(np.mean(a)) if len(a) else None

def summarize(rows,k):
    p = [r['predictions'][k] for r in rows]
    ok = [u for u in p if u['ok']]
    yes = sum(r['T'] is not None for r in rows)
    return dict(n=len(rows),yes=yes,ok=len(ok),fp=sum(u['fp'] for u in p),early=sum(u['early'] for u in p),
        silent=sum(not u['value'] for u in p),hits=sum(u['hit'] for u in ok),mae=mean([u['error'] for u in ok]),
        bias=mean([u['value']['t90']-r['T'] for r,u in zip(rows,p,strict=True) if u['ok']]),
        latency=median([u['late'] for u in ok]),errors3=sum(u['error']>=3. for u in ok),
        band=sum(u['error']<=u['value']['interval'] for u in ok),width=median([2*u['value']['interval'] for u in ok]),
        windows={str(t):[sum(u['late']<t for u in ok),sum(u['late']<t and u['hit'] for u in ok)]
                 for t in (1,3,4.5,5,10)})

def paired(rows,k):
    hands = defaultdict(dict)
    for r in rows:
        hands[r['seed']][r['group']] = r['predictions'][k]
    result = {}
    for seed,p in hands.items():
        a,b = p['frontera'],p['parcial']
        quick = a['ok'] and a['late']<5.
        result[seed] = [int(x) for x in (a['ok'] and not b['fp'],quick and not b['fp'],
            quick and a['hit'] and not b['fp'],a['ok'] and b['fp'],b['fp'] and not a['ok'],
            not a['value'] and not b['value'])]
    return result

def delta(rows,k,limit):
    common = []
    arrays = defaultdict(lambda:np.zeros(6))
    for r in rows:
        a,b = [r['predictions'][s] for s in ('45E',k)]
        if a['ok'] and b['ok']:
            common.append([a['error'],b['error']])
        def calc(p):
            return np.asarray([p['ok'],p['fp'],p['ok'] and p['late']<5.,
                               p['hit'] and p['late']<5.,p['hit'],p['early']],dtype=float)
        arrays[r['seed']] += calc(b)-calc(a)
    arr = np.array(list(arrays.values()))
    if limit:
        a,b = (paired(rows,s) for s in ('45E',k))
        arr = np.column_stack([arr,[b[j][2]-a[j][2] for j in arrays]])
    n = len(arr)
    rng = np.random.default_rng(4617)
    ci = np.percentile(arr[rng.integers(n,size=(5000,n))].sum(1),[2.5,97.5],axis=0)
    return dict(count=len(common),mae=np.mean(common,0).tolist() if common else [],
                gain=sum(r['predictions'][k]['ok'] and not r['predictions']['45E']['ok'] for r in rows),
                lost=sum(not r['predictions'][k]['ok'] and r['predictions']['45E']['ok'] for r in rows),
                newfp=sum(r['predictions'][k]['fp'] and not r['predictions']['45E']['fp'] for r in rows),
                difference=arr.sum(0).tolist(),ci=ci.T.tolist())

def lead(rows,d):
    errors,extra = [],[]
    yes = [r for r in rows if r['T']]
    mu = float(model()['median'])
    for r in yes:
        end = r['start']+r['T']
        at = int(np.floor(end-d+1.e-7))
        v = r['forecast']['steps'].get(str(at))
        if v:
            errors.append([abs(t-r['T']) for t in [mu,v[5],v[6]]])
            extra.append([end-at,v[0]<0.,abs(v[6]-r['T'])<=2.6*v[1],5.2*v[1]])
    return dict(total=len(yes),n=len(errors),mae=np.mean(errors,0).tolist() if errors else [],
                hit=(np.asarray(errors)<.5).sum(0).tolist() if errors else [],
                extra=np.mean(extra,0).tolist() if extra else [])

def prospective(rows):
    yes = [r for r in rows if r['T']]
    cases = [r for r in yes if r['forecast']['first']]
    ok = [r for r in cases if r['forecast']['first']['at']<r['T']+r['start']]
    errors = [abs(r['forecast']['first']['prediction']-r['T']) for r in ok]
    return dict(yes=len(yes),issued=len(cases),before=len(ok),hit=sum(e<.5 for e in errors),mae=mean(errors),
         median=median([r['T']+r['start']-r['forecast']['first']['at'] for r in ok]),
         false=sum(not r['T'] and bool(r['forecast']['first']) for r in rows),negative=len(rows)-len(yes))

def results(rows,limit):
    out = {}
    for k in ARMS:
        u = summarize(rows,k)
        u.update(diff=delta(rows,k,limit))
        if limit:
            u['pairs'] = np.sum(list(paired(rows,k).values()),axis=0).tolist()
        out[k] = u
    return dict(measures=out,prospective=prospective(rows),forecast={str(t):lead(rows,t) for t in (1,3,5)},
         groups={f'{a}={b}':{k:summarize([r for r in rows if r[a]==b],k) for k in ARMS}
                 for a in ('glove','group','n','neighbor') for b in sorted({r[a] for r in rows})},
         horizons={g:{str(t):lead([r for r in rows if r['group']==g],t) for t in (1,3,5)}
                   for g in ('normal','retoma','frontera')})

if __name__=='__main__':
    out = {}
    for name in SERIES:
        rows = json.loads((ROOT/name/'lecturas.json').read_text())
        out[name] = results(rows,name=='limite')
    save(ROOT/'resumen.json',out)
