"""Análisis por iluminación y auditoría de los fallos sin reestimar la regla."""
from collections import Counter,defaultdict
import json
import numpy as np
from resumen56 import read,DATA,changes,overview,save
from banco56 import ROOT
from calibrar56 import features
from candidato56 import previous

def context(rows):
    return dict(cambio=changes(rows,'56'),lectura=overview(rows,('55','56')))

def validate(rows):
    tested = 0
    for r in rows:
        p,q,w = (r['predictions'][s] for s in ('55','reloj56','56'))
        assert (p['fp'],p['early'])==(w['fp'],w['early'])
        assert not p['value'] or q['value']==w['value'] and p['value']['at']==w['value']['at']
        if not r.get('obs56'):
            continue
        m = r['reader']
        e,d = previous(m)
        v = r['obs56']
        def fixed(meta):
            t,x = features(meta,e,d,v)
            return t,x.tobytes()
        # Independencia del reloj, dados la visita y el permiso heredados.
        blind = dict(m,h={},calls=[dict(g,p=0.,veto=0.,has=False) for g in m['calls']],
               trust=[dict(g,accept=0.) for g in m['trust']],
               selection=[dict(g,support=None) for g in m.get('selection',[])])
        assert fixed(m)==fixed(blind)
        tested += 1
    return tested

def matched(rows):
    bank = defaultdict(dict)
    for r in rows:
        bank[r['seed']][r['slot']] = r
    out = {}
    for n,i in [('ida',1),('vuelta',2),('fijo',3)]:
        out[n] = {}
        for k in ['55','56']:
            both = [(a[0]['predictions'][k],a[i]['predictions'][k]) for a in bank.values()]
            delta = [y['error']-x['error'] for x,y in both if x['ok'] and y['ok']]
            out[n][k] = dict(pares=len(both),ambos=len(delta),perdidas=sum(x['ok'] and not y['ok'] for x,y in both),
                ganadas=sum(y['ok'] and not x['ok'] for x,y in both),diferencia_error=float(np.mean(delta)))
    return out

def main():
    banks = read()
    rows = sum(banks.values(),[])
    out = {k:context([r for r in rows if bool(r['spec'])==flag]) for k,flag in [('con',True),('sin',False)]}
    out['reloj_sin_reposo'] = validate(rows)
    out['contraste'] = matched(banks['luz'])
    false = [r for r in rows if r['predictions']['56']['fp']]
    out['manos_con_falsos'] = len(set(r['seed'] for r in false))
    out['rutas'] = dict(Counter(r['diag']['route'] for r in false))
    out['perdidas'] = []
    for r in rows:
        p,q = [r['predictions'][k] for k in ('55','56')]
        if p['hit'] and not q['hit']:
            out['perdidas'].append(dict(key=r['key'],banco=r['bank'],brillo=r['spec'],
                tipo=r['variant'],antes=p['error'],despues=q['error']))
    save(DATA/'Auditoria.json',out)
    for k in ('con','sin'):
        print(k,out[k]['cambio'])
    print(out['reloj_sin_reposo'],out['contraste'])

if __name__=='__main__':
    main()
