"""Informe local autocontenido y gráficos del primer examen. Sin llamadas externas."""
from itertools import groupby
from pathlib import Path
import json
import numpy as np
from entradas43 import load
from banco43 import curve,ROOT,save
from resumen43 import get,OUT


def examples():
    outcomes = {r['key']:r['predictions'] for r in get(ROOT/'cierres.json')}
    pairs = []
    for seed,it in groupby(load('examen43'),lambda e:e[0]['seed']):
        group = {r['group']:(r,seq) for r,seq in it}
        a,u = group['normal']
        b,v = group['parcial']
        horizon = min(34.,max(15.,a['T']+8.))
        axis = np.linspace(0.,horizon,151)
        def series(r):
            return np.column_stack((axis,100.*(1.-curve(axis,r)))).round(3).tolist()
        obs = [[round(x['m']['tick']-a['start'],3),round(100.*(1.-x['color']['debt']),3),
                round(100.*(1.-x['signal']['d']),3)] for x in v if x.get('signal') and
                'net' in x and x['m']['tick']%2 and 0<=x['m']['tick']-a['start']<=horizon]
        if len(obs)<2:
            continue
        result = outcomes[b['key']]
        pairs.append(dict(id=seed,t=a['T'],level=round(100.*(1.-b['level'])),stop=b['stop'],
                          real=series(a),partial=series(b),obs=obs,
                          events={m:result[m]['value']['t90'] if result[m]['value'] else None
                                  for m in ('41C','43')}))
    return sorted(pairs,key=lambda r:(not bool(r['events']['41C']),bool(r['events']['43']),r['id']))


def render():
    p = ROOT/'ejemplos.json'
    if not p.exists():
        save(p,examples())
    data = dict(d=get(ROOT/'Resultados43.json'),pairs=get(p))
    markup = Path(__file__).with_name('panel43.html').read_text()
    assert markup.count('__CAPILAR__')==1
    out = OUT/'Capilar43.html'
    out.write_text(markup.replace('__CAPILAR__',json.dumps(data,separators=(',',':'),allow_nan=False)))
    print(out,len(data['pairs']))


if __name__=='__main__':
    render()
