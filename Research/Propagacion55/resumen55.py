"""Tablas por banco y comparaciones emparejadas. No reajusta estimadores."""
from collections import Counter
import numpy as np
import csv,json,sys
from examen55 import ROOT,HERE,EXAMS,results,sealed,overview,compare,ARMS
from banco55 import SPLIT
from hashlib import sha256
DATA = HERE/'datos'

def read(keys=EXAMS):
    h = sealed()
    return {k:results(k,h) for k in keys}

def dump(name,data):
    DATA.mkdir(exist_ok=True)
    (DATA/name).write_text(json.dumps(data,ensure_ascii=False,allow_nan=False,indent=2)+'\n')

def summary(rows):
    data = overview(rows,ARMS)
    a = compare(rows,'55','54')
    change = {}
    for r in rows:
        old,new = (r['predictions'][k] for k in ('54','55'))
        for name,yes in [('gana',new['hit'] and not old['hit']),('pierde',old['hit'] and not new['hit']),
            ('añade',new['ok'] and not old['ok']),('falso_nuevo',new['fp'] and not old['fp'])]:
            if yes:
                change.setdefault(name,[]).append(r['key'])
    bad = [r for r in rows if r['predictions']['55']['fp']]
    causes = Counter(r['diag']['why'] for r in rows if r['T'] and not r['predictions']['55']['value'])
    valid = [r for r in rows if r['predictions']['55']['ok']]
    return dict(manos=len(set(r['seed'] for r in rows)),resumen=data,comparacion=a,
            mapa=compare(rows,'reloj','sin_mapa'),reloj=compare(rows,'reloj','54'),cambios=change,
            faltan=dict(causes.most_common()),falsos=dict(Counter(r['variant'] for r in bad)),
            adicionales=overview([r for r in rows if r['diag']['route']=='adicional 55'],('55',))['55'],
            sin_ajuste=sum('via55' not in r['predictions']['55']['value'] for r in valid),
            estratos={f'{k}_{s}':overview([r for r in rows if r[k]==s],('54','55'))
                for k in ('spec','glove','group','n','neighbor','variant') if all(k in r for r in rows)
                for s in sorted(set(r[k] for r in rows),key=str)},
            duracion={str(lo):overview([r for r in rows if r['T'] and lo<=r['T']<hi],('54','55'))
              for lo,hi in [(0,2),(2,3),(3,4),(4,5),(5,6),(6,8),(8,10.00001)]})

def tabulate(banks,rows):
    with (DATA/'Por-video.csv').open('w',newline='',encoding='utf-8-sig') as out:
        w = csv.writer(out)
        w.writerow(['banco','mano','toma','variante','guante','dedos','reflejo','fps','inicio_s','T90_simulado_s',
           'estado_55','motivo_55','rama_55','falso_nuevo','sha256']+
           [f'{k}_{name}' for k in ARMS for name in ['T90_s','emision_s_desde_retirada_real','error_abs_s','valida','acierto','falso','prematura']])
        for r in rows:
            a,b = [r['predictions'][k] for k in ('54','55')]
            reason = 'prematura' if b['early'] else 'falsa' if b['fp'] else 'válida' if b['ok'] else 'abstención'
            row = [r[k] for k in ['bank','seed','key','variant','glove','n','spec','fps','start','T']]
            row += [reason,r['diag']['why'],r['diag']['route'],int(b['fp'] and not a['fp']),r['sha256']]
            for k in ARMS:
                p = r['predictions'][k]
                e = p['value']
                row.extend([e['t90'] if e else None,e['at']-r['start'] if e else None,p['error'],
                    int(p['ok']),int(p['hit']),int(p['fp']),int(p['early'])])
            w.writerow(row)
    with (DATA/'Rendimiento.csv').open('w',newline='',encoding='utf-8-sig') as out:
        w = csv.writer(out)
        w.writerow(['banco','lector','videos','cruces','controles','cifras','validas','cobertura_pct','aciertos_menor_0.5',
                 'aciertos_sobre_validas_pct','MAE_s','errores_desde_3_s','falsos_control','prematuros','abstenciones','aciertos_con_menos_de_5_s_extra'])
        for k,group in [*banks.items(),('conjunto',rows)]:
            for arm,y in overview(group,ARMS).items():
                w.writerow([k,arm,y['n'],y['yes'],y['n']-y['yes'],y['ok']+y['fp'],y['ok'],round(100*y['ok']/y['yes'],3),
                  y['hits'],round(100*y['hits']/y['ok'],3) if y['ok'] else None,y['mae'],y['errors3'],y['neg_fp'],
                  y['early'],y['silent'],y['windows']['5'][1]])

def release(s):
    base = s['examen']['resumen']['54']
    for key in ('55','reloj'):
        v = s['examen']['resumen'][key]
        d = s['examen']['comparacion' if key=='55' else 'reloj']
        if ((v['ok']>base['ok'] or key=='reloj') and v['hits']>base['hits'] and v['mae']<base['mae']
             and d['maes'][1]<d['maes'][0] and all(s[k]['comparacion' if key=='55' else 'reloj']['newfp']==0 for k in EXAMS)):
            return key
    return '54'

def proof(rows,seal):
    h = json.loads((ROOT/f"prueba-{rows[0]['bank']}.json").read_text())
    assert h['seal']==seal and len(rows)==len(h['rows'])
    for r,q in zip(rows,h['rows']):
        assert r['key']==q['key'] and q['closed']==bool(r['predictions']['55']['value'])
    return {k:sum(int(v.get(k,0)) for v in h['rows']) for k in ['closed','waits','separate','repeat']}

def run(keys=EXAMS,final=True):
    h = sealed()
    banks = read(keys)
    rows = sum(banks.values(),[])
    assert len({r['key'] for r in rows})==len(rows)
    assert len(set(r['seed'] for r in rows))==sum(SPLIT[k][1] for k in keys)
    stats = {k:summary(a) for k,a in [*banks.items(),('conjunto',rows)]}
    for k,d in stats.items():
        s = d['resumen']
        print(k,[tuple(s[arm][t] for t in ['ok','hits','mae','fp','early']) for arm in ('54','55')],d['comparacion']['newfp'])
    if tuple(keys)==EXAMS:
        stats['lector'] = release(stats)
        print('recomendado',stats['lector'])
    if final:
        stats['pruebas'] = {k:proof(a,h) for k,a in banks.items()}
    stats['sello'] = h
    if final:
        dump('Resultados.json',stats)
        tabulate(banks,rows)
    else:
        (ROOT/'avance.json').write_text(json.dumps(stats))
    return stats

if __name__=='__main__':
    run(sys.argv[2:] or EXAMS,sys.argv[1:]!=[] and sys.argv[1]=='final')
