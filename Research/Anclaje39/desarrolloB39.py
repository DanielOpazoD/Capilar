"""Comparar estimadores sobre la misma regla en los bancos de selección, sin cargar el examen."""
import json
import numpy as np
from banco39 import ROOT,frames,MARGINS
from politicaB39 import first
from observar39 import save


def compare(rows,mode):
    errs = {k:[] for k in ('t90','t99','short','middle','long')}
    alarms = []
    for r,history in rows:
        v = first(history,mode)
        if v is None:
            continue
        t = r['T']
        if not t or v['at']<r['start']+t-1.e-7:
            alarms.append(dict(group=r['seed'],kind=r['kind'],at=v['at']))
            continue
        if r['kind']!='positivo':
            continue
        err = v['t90']-t
        errs['short' if t<=8. else 'middle' if t<=10. else 'long'].append(err)
        if t>10.:
            for k,s in [('t90',t),('t99',r['rest'])]:
                for dt in MARGINS:
                    if v['at']<=r['start']+s+dt<40.:
                        errs[k].append(err)
    def result(a):
        return dict(n=len(a),hits=sum(abs(x)<.5 for x in a),mae=float(np.mean(np.abs(a))) if a else None,
                    bias=float(np.mean(a)) if a else None)
    return dict(alarms=alarms,**{k:result(v) for k,v in errs.items()})


if __name__=='__main__':
    rows = [(r,json.loads((ROOT/b/'escalas'/(r['key']+'.json')).read_text()))
            for b in ('ajuste','riesgo') for r in frames(b)]
    out = {k:compare(rows,k) for k in ('base','robusto','escalas','mixto')}
    save(ROOT/'desarrolloB.json',out)
    print(out)
