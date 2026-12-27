"""Diagnóstico posterior. Separar el rendimiento de cada reloj del de la puerta de emisión."""
from collections import Counter,defaultdict
import csv,json
import numpy as np
from banco53 import BANK,ROOT,OUT,EXAMS
from examen53 import ALL,sealed
from candidato53 import clock,CLOCKS
from resumen53 import pretty,DATA,read,clocks

def summary(values):
    n = len(values)
    errs = np.asarray(values)
    return dict(n=n,mae=float(errs.mean()) if n else None,hits=int((errs<.50).sum()))

def delay(rows):
    group = defaultdict(list)
    for r in rows:
        m = r['reader']
        d = r['diag']
        x = r['predictions']['53']
        if not d['wait']:
            continue
        u = m['trust'][0]
        p = m['calls'][0]
        available = r['T'] and p['at']>=r['start']+r['T']-1.e-7
        before = abs(min(p['span'],clock(p,u)[0])-r['T']) if available else None
        record = (before,x['error'] if x['ok'] else None,x['fp'],r['T'],x['late'])
        group['todas'].append(record)
        group[d['wait']].append(record)
        group[d['route']].append(record)
    data = {}
    for label,g in group.items():
        paired = [(a,b) for a,b,*_ in g if a is not None and b is not None]
        data[label] = dict(n=len(g),no_cross=sum(t is None for a,b,f,t,l in g),
             initially_early=sum(a is None and t is not None for a,b,f,t,l in g),
             hits_before=sum(a is not None and a<.5 for a,b,*_ in g),
             hits_after=sum(b is not None and b<.5 for a,b,*_ in g),
             rescued=sum(b is not None and b<.5 and (a is None or a>=.5) for a,b,*_ in g),
             lost=sum(a is not None and a<.5 and (b is None or b>=.5) for a,b,*_ in g),
             fp_after=sum(f for a,b,f,*_ in g),common_before=summary([a for a,b in paired]),
             common_after=summary([b for a,b in paired]))
    return data

def patterns(rows):
    # Solo los videos confirmados por 53 con el mapa disponible y las propuestas simultáneas.
    groups = defaultdict(list)
    for r in rows:
        d,x = r['diag'],r['predictions']['53']
        if 'index' not in d or not x['ok']:
            continue
        u = r['reader']['trust'][d['index']]
        votes = u['t']+[u['phase'][0]]
        # El desacuerdo se calcula con los relojes continuos y de fase. Los especialistas
        # en pausa divergen por diseño incluso ante curvas sin pausas.
        spread = float(np.ptp(np.array(votes)[[0,1,3,4,9]]))
        for key in ['todas','forma '+r['group'],'combinación '+d['mix'],
                    'dispersión '+('menor de 0,5' if spread<.50 else '0,5 a 1' if spread<1. else '1 o más'),
                    'confianza '+('baja' if max(u['hit'])<.50 else 'media' if max(u['hit'])<.7 else 'alta')]:
            groups[key].append(r)
    return {k:clocks(v) for k,v in groups.items()}

def pairs(tag):
    a = []
    for name in EXAMS:
        for n in BANK[name][1]:
            x = json.loads((ROOT/'pares'/f'{n}.json').read_text())
            assert x['seal']==tag
            a.extend(x['pairs'])
    assert all(v.get('equal',True) for v in a)
    return {k:dict(n=len(g),checked=sum(r['checked'] for r in g),
            equal=sum(r.get('equal',False) for r in g),number=sum(bool(r.get('event')) for r in g),
            seconds_max=max(r['relative'] for r in g),full=sum(r['relative']>=10.-1.e-7 for r in g))
            for k in EXAMS for g in [[r for r in a if r['bank']==k]]}

def placebos(rows):
    tests = json.loads((ROOT/'placebo.json').read_text())
    assert {r['key'] for r in rows if r['diag']['wait']}=={x['key'] for x in tests}
    assert len(tests)==len({x['key'] for x in tests})
    data = {}
    for key in [*ALL,'total']:
        g = [x for x in tests if key=='total' or x['name']==key]
        d = dict(n=len(g),initial_crossed=sum(x['seen'] for x in g),real=sum(x['number'] for x in g),
                 hits=sum(x['hit'] for x in g))
        for name in ['flat','spot']:
            d[name] = dict(old=sum(x[name]['old'] for x in g),old_wait=sum(x[name]['old_delayed'] for x in g),
                    number=sum(x[name]['number'] for x in g),newfp=sum(x[name]['newfp'] for x in g),
                    false_number=sum(x[name]['number'] and not x['seen'] for x in g))
        data[key] = d
    with (OUT/'Placebos.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w = csv.writer(f)
        w.writerow(['banco','video','motivo','cruce_ya_visible','cifra_real','acierto_real','52_congelado','53_congelado','52_ruido_brillo','53_ruido_brillo'])
        for x in tests:
            w.writerow([x['name'],x['key'],x['wait'],x['seen'],x['number'],x['hit'],
                        x['flat']['old'],x['flat']['number'],x['spot']['old'],x['spot']['number']])
    return data

def main():
    tag = sealed()
    banks = read()
    DATA.mkdir(exist_ok=True)
    out = {}
    with (OUT/'Relojes.csv').open('w',encoding='utf-8-sig',newline='') as file:
        w = csv.writer(file)
        w.writerow(['banco','grupo','reloj','validas_con_mapa','aciertos','error_medio'])
        for k,rows in banks.items():
            s = patterns(rows)
            out[k] = dict(delay=delay(rows),pattern=s)
            for g,d in s.items():
                for key,v in d.items():
                    w.writerow([k,g,key,v['n'],v['hits'],v['mae']])
    pretty(DATA/'Relojes.json',out)
    pretty(DATA/'Gemelos.json',pairs(tag))
    pretty(DATA/'Placebos.json',placebos(sum(banks.values(),[])))

if __name__=='__main__':
    main()
