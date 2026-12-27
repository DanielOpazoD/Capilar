"""Separar el error de retirada del error en la posición estimada del cruce."""
import json
from math import hypot
import numpy as np
from banco40 import ROOT
from observar39 import save
from politicaB40 import clock


def summary(rows):
    def stats(v):
        e = np.array(v)
        a = abs(e)
        return dict(mae=float(a.mean()),bias=float(e.mean()),median=float(np.median(a)),
                    maximum=float(a.max()),hit=int((a<.50).sum()),ge1=int((a>=1.).sum()))
    if not rows:
        return dict(n=0)
    start,end,contact,delta = [np.array(z) for z in zip(*rows)]
    return dict(n=len(rows),start=stats(start),crossing=stats(end),
                measured=stats(end-start),center_radius=stats(contact),
                without_correction=stats(end-start-delta),within_150ms=int((abs(start)<=.15).sum()))


def evaluate(suffix):
    rows = []
    for s in json.loads((ROOT/('cierres'+suffix+'.json')).read_text()):
        if s['arm']!='40'+suffix or not s['value'] or not s['T']:
            continue
        e = s['value']
        p = ROOT/s['bank']
        spec = next(x for x in json.loads((p/f"{s['group']}.json").read_text()) if x['key']==s['key'])
        dist = hypot(*(np.asarray(spec['center'])-e['contact']))/e['radius']
        delta = 0.
        if suffix:
            x = next(x for x in json.loads((p/'modelo'/(s['key']+'.json')).read_text())
                      if x['m']['tick']==e['at'])
            delta = e['t90']-clock(x,None)
        rows.append((s,(e['onset']-s['start'],e['instant']-s['start']-s['T'],dist,delta)))
    # El contraste sin corrección mantiene fijos los videos y las fechas de emisión.
    # El centro corresponde a la proyección de reposo. No demuestra seguimiento perfecto.
    return {k:summary([x for s,x in rows if test(s)]) for k,test in [
        ('todos',lambda s:True),('con_guante',lambda s:s['glove']),
        ('varios',lambda s:s['fingers']>1),('cortos',lambda s:s['T']<=10.),
        ('largos',lambda s:10.<s['T']<=18.),('extremos',lambda s:s['T']>18.)]}


if __name__=='__main__':
    result = {k:evaluate(k[2:]) for k in ('40','40B')}
    save(ROOT/'atribucion.json',result)
    for key,a in result.items():
        s = a['todos']
        print(key,s['n'],s['within_150ms'],s['start']['mae'],s['crossing']['mae'],
              s['center_radius']['maximum'],s['without_correction'])
