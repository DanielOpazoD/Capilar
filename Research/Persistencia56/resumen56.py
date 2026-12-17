"""Evaluación pareada, exportación por toma y elección preespecificada."""
from collections import Counter
from hashlib import sha256
import csv,json,sys
import numpy as np
from banco56 import HERE,OUT,ROOT,BANK,SPLIT,EXAMS,save
from examen56 import sealed,results,overview,compare,ARMS

DATA = HERE/'datos'
def read():
    seal = sealed()
    banks = {k:results(k,seal) for k in EXAMS}
    allkeys,hands,hashes = set(),set(),set()
    for k,rows in banks.items():
        ids = {r['seed'] for r in rows}
        keys = {r['key'] for r in rows}
        raw = {r['sha256'] for r in rows}
        assert len(rows)==len(keys)==SPLIT[k][1]*SPLIT[k][2] and ids==set(BANK[k][1])
        assert allkeys.isdisjoint(keys) and hands.isdisjoint(ids) and hashes.isdisjoint(raw)
        allkeys.update(keys)
        hands.update(ids)
        hashes.update(raw)
    assert len(hands)==632 and len(allkeys)==5056
    return banks

def changes(rows,arm):
    a = compare(rows,arm,'55')
    pairs = [(r['predictions']['55'],r['predictions'][arm]) for r in rows]
    a.update(aciertos_ganados=sum(q['hit'] and not p['hit'] for p,q in pairs),
        aciertos_perdidos=sum(p['hit'] and not q['hit'] for p,q in pairs),
        aciertos_adicionales=sum(q['hit'] and not p['ok'] for p,q in pairs))
    return a

def election(banks):
    main = banks['examen']
    total = sum(banks.values(),[])
    data = overview(main,ARMS)
    def wins(k):
        p,q = data['55'],data[k]
        a = changes(main,k)
        return (q['mae']<p['mae'] and q['hits']>p['hits'] and a['maes'][1]<a['maes'][0] and
              not any(r['predictions'][k]['fp'] and not r['predictions']['55']['fp'] for r in total))
    if wins('56') and data['56']['ok']>data['55']['ok']:
        return '56'
    return 'reloj56' if wins('reloj56') else '55'

def strata(rows):
    core = ('55','56')
    out = {}
    for k in ('spec','glove','n','neighbor','fps','group','variant'):
        for v in sorted({r[k] for r in rows},key=str):
            out[f'{k}={v}'] = overview([r for r in rows if r[k]==v],core)
    for x,y in ((0,3),(3,5),(5,8),(8,10.001)):
        out[f'{x}+'] = overview([r for r in rows if r['T'] and x<=r['T']<y],core)
    return out

def report(rows):
    cause = lambda r: r['reader']['reason'] if not r['reader']['calls'] else r['diag']['why']
    p = overview(rows,ARMS)
    add = [r for r in rows if r['diag']['route']=='adicional 56']
    return dict(manos=len(set(r['seed'] for r in rows)),resumen=p,
        diferencias={arm:changes(rows,arm) for arm in ARMS[1:]},estratos=strata(rows),
        adicionales=overview(add,['56'])['56'],abstenciones=dict(Counter(cause(r) for r in rows
           if not r['predictions']['56']['value']).most_common()),
        falsos=dict(Counter(r['variant'] for r in rows if r['predictions']['56']['fp'])),
        nuevos=[r['key'] for r in rows if r['predictions']['56']['fp'] and not r['predictions']['55']['fp']])

def table(rows):
    columns = ['bank','seed','key','sha256','glove','n','neighbor','fps','variant','spec','start','T']
    header = ['banco','mano','video','sha256','guante','dedos','vecino','fps','tipo','reflejo','retirada_s','T90_simulado_s']
    for arm in ARMS:
        header.extend([arm+'_'+f for f in ('T90_s','emision_s','estado','error_s','acierto')])
    header.extend(['ruta','motivo','registro','apoyo_luz','diferencia_grupos_s'])
    data = []
    for r in rows:
        line = [r[k] for k in columns]
        for arm in ARMS:
            p = r['predictions'][arm]
            e = p['value']
            state = 'prematura' if p['early'] else 'sin cruce' if p['fp'] else 'válida' if p['ok'] else 'abstención'
            line += [(e or {}).get('t90'),e['at']-r['start'] if e else None,state,p['error'],int(p['hit'])]
        v = r.get('obs56',{})
        c = v.get('check')
        line.extend([r['diag']['route'],r['diag']['why'],r['reader']['reason'],v.get('memoria',{}).get('glare'),
                 np.ptp(c['halves']) if c else None])
        data.append(line)
    for name,filt in [('Por-video',lambda r:True),('Falsos-positivos',lambda r:r['predictions']['56']['fp']),
                      ('Adicionales',lambda r:r['diag']['route']=='adicional 56')]:
        with (OUT/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
            w = csv.writer(f)
            w.writerow(header)
            w.writerows(line for line,r in zip(data,rows) if filt(r))

def verify(banks):
    q = []
    h = sealed()
    for k,rows in banks.items():
        a = json.loads((ROOT/f'prueba-{k}.json').read_text())
        assert h==a['seal']
        for r,v in zip(rows,a['rows'],strict=True):
            assert r['key']==v['key']
            assert bool(r['predictions']['56']['value'])==v['closed']
            assert v['waits']==sum(s['action']=='esperar' for s in r['diag']['trail'])
        q.extend(a['rows'])
    save(DATA/'Pruebas.json',{key:sum(r.get(key,0) for r in q) for key in ('closed','waits','separate','repeat')})

def main():
    banks = read()
    selected = election(banks)
    rows = sum(banks.values(),[])
    DATA.mkdir(exist_ok=True)
    out = dict(sello=sealed(),eleccion=selected,conjunto=report(rows),pruebas={k:report(a) for k,a in banks.items()})
    save(DATA/'Resultados.json',out)
    table(rows)
    for k in list(banks)+['conjunto']:
        q = out['pruebas'][k] if k!='conjunto' else out[k]
        print(k,[tuple(a[w] for w in ('yes','ok','hits','mae','fp','early')) for a in q['resumen'].values()],flush=True)
    print(selected,out['conjunto']['diferencias']['56'])
    if 'final' in sys.argv:
        verify(banks)

if __name__=='__main__':
    main()
