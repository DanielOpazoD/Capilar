"""Réplica sin modificar el lector principal. Las tres variantes comparten las admisiones de 34."""
import csv
import json
import numpy as np
import torch
from datos34 import ROOT,save
from decidir34 import load
from evaluar34 import (summary,infer_bank,report,change,weights,bounds,pairs,READOUT)
from evaluar31 import resampled_q
from red34 import infer,ARMS
from rejilla34 import inputs

EXTRA=('dinamico','estable')
BANKS=('replica','adversos')


def test(bank):
    rows=infer_bank(bank,load())
    keys,_,g=inputs(bank)
    use=[r for r in rows if not r['reason']]
    if not np.array_equal(keys,[r['key'] for r in use]):
        raise ValueError('Orden incorrecto de la réplica')
    values=infer(g,'estable')[:,:,0].mean(1)
    if not np.isfinite(values).all():
        raise ValueError('Predicción inválida')
    for r,y in zip(use,values,strict=True):
        if 'total' in r:
            r['dinamico']=float(r['net'][ARMS.index('mapa'),:,0].mean())
            r['estable']=float(y)
    return rows


def compare(rows):
    d=summary(rows)
    primary=[r for r in rows if not r['rep']]
    for name in EXTRA:
        if any((name in r)!=('total' in r) for r in rows):
            raise ValueError('Se alteró la decisión de medir')
        d['overall'][name]=report(primary,name)
        d['changes']['total-'+name]=change(primary,'total',name)
        d['changes']['base-'+name]=change(primary,'base',name)
    d['changes']['dinamico-estable']=change(primary,'dinamico','estable')
    for kind in ('ruido','fino','amplio'):
        sample=[(a,b) for a,b in pairs(rows,kind) if 'total' in a and 'total' in b]
        w,ix=weights([a for a,b in sample])
        w=w[:,ix]
        t=np.array([b['T']-a['T'] for a,b in sample])
        p95={}
        for name in ('total',*EXTRA):
            y=np.array([b[name]-a[name] for a,b in sample])
            if kind=='ruido':
                p95[name]=resampled_q(abs(y),w,.95)
                stats=dict(mean=float(abs(y).mean()),p95=float(np.quantile(abs(y),.95)),
                           p95CI=bounds(p95[name]),over=int((abs(y)>=.5).sum()))
            else:
                stats=dict(slope=float(t@y/(t@t)),order=int((y>0).sum()),true=float(t.mean()),
                           estimated=float(y.mean()),slopeCI=bounds((w@(y*t))/(w@(t*t))))
            d[kind]['total'][name]=stats
        if p95:
            d[kind]['p95StableMinusMapCI']=bounds(p95['estable']-p95['dinamico'])
    s=d['overall']
    noise=d['ruido']['total']
    d['criteria']=dict(stability=noise['estable']['p95']<noise['dinamico']['p95'],
                       precision=s['estable']['hits']>=s['dinamico']['hits'],
                       mae=s['estable']['mae']<s['total']['mae'],alarms=not d['addedAlarms'])
    return d


def run():
    rows=sum([test(bank) for bank in BANKS],[])
    d=compare(rows)
    keys=['bank','key','group','kind','rep','T','glove','n','w','reason','start','onset',
          *READOUT,'radius','directo',*ARMS,*EXTRA,'digest']
    with (ROOT/'replica.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,keys,extrasaction='ignore')
        writer.writeheader()
        writer.writerows(rows)
    save(ROOT/'replica.json',d)
    for k in ('base','total',*EXTRA):
        m=d['overall'][k]
        print(k,m['read'],m['hits'],m['mae'],m['fp'],m['controls'],
              d['ruido']['base' if k=='base' else 'total'][k]['p95'])
    print(d['criteria'])


if __name__=='__main__':
    torch.set_num_threads(2)
    run()
