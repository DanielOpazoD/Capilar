"""Convertir observaciones y conservar también los motivos de abstención."""
from collections import Counter
import json,numpy as np
from preparar51 import cases
from curvas51 import context
from banco51 import ROOT,BANK,verify

def cached(r):
    key = r['key']
    e,h = json.loads((ROOT/'previa'/(key+'.json')).read_text())
    with np.load(ROOT/'medidas'/(key+'.npz'),allow_pickle=False) as data:
        d = dict(data)
    return d,e,h

def inputs(d,e):
    prior = e and abs(e['at']-float(d['at']))<1.e-7
    aux = context(e) if prior else np.zeros(8,dtype='f')
    return dict(x=d['x'],g=d['g'],info=aux,has=bool(d['has']),u=d['series'],
                at=float(d['at']),onset=float(d['onset']))

def group(data):
    return {k:np.stack([u[k] for u in data]) for k in data[0]}

def train_data():
    verify()
    a,b = [],[]
    hands = set()
    count = 0
    for name in ('anteriores','curso'):
        for _,r in cases(name):
            d,e,_ = cached(r)
            hands.add(r['seed'])
            count += 1
            assert r['seed'] not in BANK['examen'][1] and r['seed'] not in BANK['piloto'][1]
            epoch = r['start']+r['T'] if r['T'] else np.inf
            if 'x' in d:
                if e and e['at']>=epoch-1.e-7 and abs(float(d['at'])-e['at'])<1.e-7:
                    a.append(dict(**inputs(d,e),target=r['T'],hand=r['seed']))
            if 'full_x' in d:
                d = {k[5:]:v for k,v in d.items() if k.startswith('full_')}
            if 'x' in d and 9.8-1.e-7<=d['at']-d['onset']<=10.+1.e-7:
                b.append(dict(**inputs(d,None),target=r['T'] or 0.,hand=r['seed'],
                         valid=bool(d['at']>=epoch-1.e-7)))
    print('formación',len(hands),count,'ajustes',len(a),'largos',len(b),flush=True)
    return group(a),group(b)

def observe_set(name):
    rows,measurements = [],[]
    for folder,r in cases(name):
        d,e,h = cached(r)
        index = None
        if 'x' in d:
            index = len(measurements)
            measurements.append(inputs(d,e))
        rows.append(dict(r,prior=e,legacy=h,index=index,location=str(d['reason'])))
    assert len({r['key'] for r in rows})==len(rows)
    return rows,group(measurements)
