"""Comparación posterior. El lector ya terminó antes de abrir las referencias."""
import csv
from collections import Counter,defaultdict
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np
import torch

from banco32 import translation, BANKS
from escena32 import Hand,LABELS
from red32 import load,predict
from seguir32 import routes


@lru_cache(1)
def scene(seed):
    return Hand(seed)


def twins(work,split):
    with np.load(work/(split+'.npz')) as f:
        x,y,c,seeds = (f[k] for k in ('x','y','c','seed'))
    assert np.array_equal(x[::2,:,:,3:],x[1::2,:,:,3:])
    assert np.array_equal(seeds[::2],seeds[1::2])
    net = load(work/'partes32.pt')
    out = {}
    for name,a in [('doble',x),('sin_contacto',np.tile(x[:,:,:,3:],(1,1,1,2)))]:
        center,m,labels = predict(net,a)
        d = np.linalg.norm(center-c,axis=1)
        ok = d<=8.
        if name=='sin_contacto':
            np.testing.assert_allclose(center[::2],center[1::2],atol=.001)
        r = out[name] = dict(n=len(c),near=int(ok.sum()),pairs=int(ok.reshape(-1,2).all(1).sum()),
                             median=float(np.median(d)),p95=float(np.quantile(d,.95)))
        for phase,n,phase_name in [(0,7,'antes'),(1,4,'despues')]:
            ref = y[:,phase]
            pred = labels[:,phase]
            r[phase_name] = {LABELS[k]:float(np.sum((ref==k)&(pred==k))/np.sum((ref==k)|(pred==k)))
                              for k in range(n)}
    return out


def follow(r,p,route,stop=None):
    # Identidad por profundidad de la superficie en el píxel muestreado. Sin
    # apoyarse solo en la distancia al centro, que puede caer fuera del dedo.
    q = p[route]
    result = dict(available=False,end=False,all=False,pad=False,near=False,changed=False,
                  neighbor=False,wrong=False,max=None,final=None,first=None,gap=None)
    if 'time' not in q or p['start'] is None:
        return result
    h = scene(r['seed'])
    t = np.array(q['time'])
    rel = t-r['start']
    xy = np.array(q['center'])
    # Se evalúa lo visible tras retirar al operador (duración máxima 0,50 s).
    a = np.flatnonzero(rel>=.5-1.e-6)
    if stop is not None:
        if not len(a) or stop<t[a[0]]-.11 or stop>t[-1]+.11:
            return result
        j = a[np.argmin(abs(t[a]-stop))]
        if abs(t[j]-stop)>.11:
            return result
        a = a[a<=j]
    if not len(a):
        return result
    points = xy[a]-translation(rel[a],h,r['kind'])
    x,y = np.rint(points).astype(int).T
    valid = (x>=0)&(x<90)&(y>=0)&(y<160)
    owner = np.full(len(x),-1)
    owner[valid] = h.owner[y[valid],x[valid]]
    target = r['target']
    same = owner==target
    pad = same & h.pad[y.clip(0,159),x.clip(0,89)]
    d = np.linalg.norm(points-h.centers[target],axis=1)
    return dict(available=True,end=bool(same[-1]),all=bool(same.all()),pad=bool(pad.all()),
                near=bool((d<=8.).all()),changed=bool(same[0] and np.any((owner>=0)&~same)),
                neighbor=bool(np.any((owner>=0)&~same)),wrong=bool(owner[-1]>=0 and not same[-1]),
                max=float(d.max()),first=float(d[0]),final=float(d[-1]),
                gap=float(np.diff(t[a]).max(initial=0.)))


def compare(r,p):
    rec = {k:r[k] for k in ('key','seed','kind','glove','n','direction','target','T','sha256')}
    rec['decoy'] = r.get('decoy')
    rec['start_error'] = None if p['start'] is None else p['start']-r['start']
    for route in ['old','new','net']:
        data = follow(r,p,route)
        rec.update({route+'_'+k:v for k,v in data.items()})
        if route!='net':
            rec[route+'_reasons'] = ' / '.join(p[route]['reasons'])
    for name,t in routes(p).items():
        rec[name] = t
        if t is None:
            continue
        route = 'old' if name in ('base','veto') else 'new'
        trajectory = follow(r,p,route,p['start']+t)
        rec.update({name+'_t90_'+k:v for k,v in trajectory.items()})
        if r['T'] is not None:
            rec[name+'_error'] = t-r['T']
    return rec


def count(rows,prefix):
    return {k:sum(r.get(prefix+'_'+k,False) for r in rows) for k in
            ('available','end','all','pad','near','changed','neighbor','wrong')}


def stats(rows):
    signals = [r for r in rows if r['T'] is not None]
    negatives = [r for r in rows if r['T'] is None]
    result = dict(signals=len(signals),controls=len(negatives))
    if signals:
        result['onset10'] = sum(r['start_error'] is not None and abs(r['start_error'])<=.100001 for r in signals)
        for route in ('old','new','net'):
            result[route] = count(signals,route)
            by = defaultdict(list)
            for r in signals:
                by[r['seed']].append(r[route+'_all'])
            result[route]['pairs'] = sum(len(pair)==2 and all(pair) for pair in by.values())
            result[route]['n_pairs'] = sum(len(pair)==2 for pair in by.values())
    for key in ['base','veto','guia','verificada','final32']:
        used = [r for r in signals if r[key] is not None]
        err = np.array([r[key+'_error'] for r in used])
        end = [abs(r[key+'_error']+r['start_error']) for r in used]
        fp = [r for r in negatives if r[key] is not None]
        result[key] = dict(n=len(used),hits=int(sum(abs(err)<.5)),fp=len(fp),
                           types=dict(Counter(r['kind'] for r in fp)),end50=sum(e<.5 for e in end),
                           mae=float(abs(err).mean()) if used else None,
                           bias=float(err.mean()) if used else None,
                           p95=float(np.quantile(abs(err),.95)) if used else None,
                           until=count(used,key+'_t90'),
                           joint=sum(abs(r[key+'_error'])<.5 and r[key+'_t90_all'] and abs(r['start_error'])<=.100001 for r in used))
    return result


def bootstrap(rows):
    # Remuestreo pareado de familias, manteniendo ambos dedos y su control juntos.
    groups = defaultdict(list)
    for r in rows:
        groups[r['seed']].append(r)
    def difference(group):
        def values(k):
            p = [r for r in group if r[k] is not None]
            e = [abs(r[k+'_error']) for r in p if r['T'] is not None]
            return np.array([len(e),sum(t<.5 for t in e),len(p)-len(e),sum(e)])
        return np.stack([values(k) for k in ('base','final32')])
    a = np.array([difference(group) for group in groups.values()])
    rng = np.random.default_rng(32345)
    ids = rng.integers(len(a),size=(10000,len(a)))
    totals = a[ids].sum(1)
    n,hit,fp,err = totals.transpose(2,0,1)
    out = {}
    for name,v in [('lecturas',n),('aciertos',hit),('fp',fp),('mae',err/np.maximum(n,1)),
                   ('precision',hit/np.maximum(n,1))]:
        out[name] = np.quantile(v[:,1]-v[:,0],[.025,.975]).tolist()
    return out


def evaluate(work,out,bank):
    torch.set_num_threads(2)
    folder = work/bank
    with (folder/'salida.jsonl').open() as f:
        records = list(map(json.loads,f))
    pred = {r['key']:r for r in records}
    ref = list(map(json.loads,(folder/'truth.jsonl').read_text().splitlines()))
    first,n = BANKS[bank]
    assert {r['seed'] for r in ref}==set(range(first,first+n))
    repeats = {'intruso':2,'factorial':4,'solo_vecino':1}.get(bank,3)
    assert len(ref)==len(records)==len(pred)==len({r['key'] for r in ref})==n*repeats
    rows = []
    for r in ref:
        assert r['sha256']==sha256((folder/'clips'/(r['key']+'.mp4')).read_bytes()).hexdigest()
        rows.append(compare(r,pred[r['key']]))
    with (out/(bank+'.csv')).open('w',encoding='utf-8-sig') as f:
        w = csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        w.writeheader()
        w.writerows(rows)
    report = dict(total=stats(rows),diferencia95=bootstrap(rows))
    for name,test in [('dos',lambda r:r['n']==2),('tres',lambda r:r['n']==3),
                      ('guante',lambda r:r['glove']),('sin_guante',lambda r:not r['glove']),
                      ('lento',lambda r:(r['T'] or 0)>=6),
                      ('izquierda',lambda r:r['target']==0),('derecha',lambda r:r['target']==r['n']-1)]:
        report[name] = stats([r for r in rows if test(r)])
    if bank in ('desarrollo','examen'):
        report['gemelos'] = twins(work,'gemelos' if bank=='examen' else 'desarrollo')
    (out/(bank+'.json')).write_text(json.dumps(report,indent=2,allow_nan=False,ensure_ascii=False)+'\n')
    print(bank,report['total'],report.get('gemelos',{}).get('doble'),flush=True)


if __name__=='__main__':
    for bank in sys.argv[3:]:
        evaluate(Path(sys.argv[1]),Path(sys.argv[2]),bank)
