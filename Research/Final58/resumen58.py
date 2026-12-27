"""Evaluación pareada, exportación por toma y elección preespecificada."""
from collections import Counter
from hashlib import sha256
import csv,json,sys
import numpy as np
from banco58 import HERE,OUT,ROOT,BANK,SPLIT,EXAMS,save
from examen58 import sealed,results,overview,compare,ARMS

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
    assert len(hands)==512 and len(allkeys)==3904
    return banks

def changes(rows,arm):
    a = compare(rows,arm,'57')
    pairs = [(r['predictions']['57'],r['predictions'][arm]) for r in rows]
    a.update(aciertos_ganados=sum(q['hit'] and not p['hit'] for p,q in pairs),
        aciertos_perdidos=sum(p['hit'] and not q['hit'] for p,q in pairs),
        aciertos_adicionales=sum(q['hit'] and not p['ok'] for p,q in pairs))
    return a

def election(banks):
    total = sum(banks.values(),[])
    all_ = overview(total,ARMS)
    for k in ('58','vigilancia','reloj'):
        a = changes(total,k)
        p,q = all_['57'],all_[k]
        if (q['ok']>=p['ok']+int(k=='58') and q['hits']>p['hits'] and q['mae']<p['mae']
            and a['maes'][1]<a['maes'][0] and a['newfp']==0):
            return k
    return '57'

def twins(rows):
    # Tiempos candidatos sin permiso, a idéntico instante y después del cruce programado.
    active = [r for r in rows if r.get('x') and r['T'] and r['x']['at']+1.e-7>=r['start']+r['T']]
    def side(key,part):
        errors = np.array([abs(r['x'][key]['time']-r['T']) for r in part])
        return dict(n=len(errors),hits=int((errors<.5).sum()),mae=float(errors.mean()) if len(errors) else None)
    return {name:{k:side(k,part) for k in ('media','campo')} for name,part in
            [('todos',active),('con_foco',[r for r in active if r['spec']]),('sin_foco',[r for r in active if not r['spec']])]}

def strata(rows):
    core = ARMS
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
    add = [r for r in rows if r['diag']['route']=='adicional 58']
    return dict(manos=len(set(r['seed'] for r in rows)),resumen=p,relojes=twins(rows),
        diferencias={arm:changes(rows,arm) for arm in ARMS[1:]},estratos=strata(rows),
        adicionales=overview(add,['58'])['58'],abstenciones=dict(Counter(cause(r) for r in rows
           if not r['predictions']['58']['value']).most_common()),
        falsos=dict(Counter(r['variant'] for r in rows if r['predictions']['58']['fp'])),
        nuevos=[r['key'] for r in rows if r['predictions']['58']['fp'] and not r['predictions']['57']['fp']])

def table(rows):
    columns = ['bank','seed','key','sha256','glove','n','neighbor','fps','variant','spec','start','T']
    header = ['banco','mano','video','sha256','guante','dedos','vecino','fps','tipo','reflejo','retirada_s','T90_simulado_s']
    for arm in ARMS:
        header.extend([arm+'_'+f for f in ('T90_s','emision_s','estado','error_s','acierto')])
    header.extend(['ruta','motivo','registro','apoyo_luz','diferencia_grupos_s'])
    header.extend(['reloj_rgb_s','reloj_tejido_s','apoyo_foco57','permiso57','correccion_color','cambio57'])
    header.extend(['media_s','campo_s','proyeccion_residuo','evidencia_final','permiso58','cambio58'])
    data = []
    for r in rows:
        line = [r[k] for k in columns]
        for arm in ARMS:
            p = r['predictions'][arm]
            e = p['value']
            state = 'prematura' if p['early'] else 'sin cruce' if p['fp'] else 'válida' if p['ok'] else 'abstención'
            line += [(e or {}).get('t90'),e['at']-r['start'] if e else None,state,p['error'],int(p['hit'])]
        v = r.get('obs56') or {}
        c = v.get('check')
        line.extend([r['diag']['route'],r['diag']['why'],r['reader']['reason'],v.get('memoria',{}).get('glare'),
                 np.ptp(c['halves']) if c else None])
        x = r.get('obs57') or {}
        line.extend([x.get(k,{}).get('time') for k in ('raw','clean')])
        line.extend([x.get('signal',[None])[0],x.get('cal',[None]*10)[9],x.get('signal',[None]*6)[5],
                   (r['predictions']['57']['value'] or {}).get('via57')])
        visit = r.get('x') or {}
        c = visit.get('cal',[None]*14)
        line.extend([visit.get(k,{}).get('time') for k in ('media','campo')])
        line.extend([visit.get('pre',[None]*3)[2],c[10],c[12],(r['predictions']['58']['value'] or {}).get('via58')])
        data.append(line)
    for name,filt in [('Por-video',lambda r:True),('Falsos-positivos',lambda r:r['predictions']['58']['fp']),
                      ('Adicionales',lambda r:r['diag']['route']=='adicional 58')]:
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
            assert bool(r['predictions']['58']['value'])==v['closed']
            assert v['waits']==sum(s['action']=='esperar' for s in r['diag']['trail'])
        q.extend(a['rows'])
    save(DATA/'Pruebas.json',{key:sum(r.get(key,0) for r in q) for key in ('closed','waits','separate','repeat','veto')})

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
    print(selected,out['conjunto']['diferencias']['58'])
    if 'final' in sys.argv:
        verify(banks)

if __name__=='__main__':
    main()
