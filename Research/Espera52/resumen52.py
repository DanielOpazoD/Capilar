"""Resultados pareados, errores por mecanismo, coste de la espera y pares idénticos."""
import os,json,csv
from collections import Counter,defaultdict
import numpy as np
from banco52 import BANK,ROOT,HERE,OUT
from examen52 import EXAMS,sealed,results
from evaluar52 import overview,compare,ARMS
from sitio51 import identity
from entrenar52 import label
from modelos52 import LABELS
from verificar52 import equivalent

def dump(path,x):
    path.write_text(json.dumps(x,indent=1,ensure_ascii=False,allow_nan=False)+'\n')

def read(name):
    rows = json.loads((ROOT/f'resultados-{name}.json').read_text())
    sites = json.loads((ROOT/f'sitios-{name}.json').read_text())
    return [dict(r,site=sites.get(r['key'])) for r in rows]

def compare_pair(r):
    return r['predictions']['51'],r['predictions']['52']

def outcome(row):
    if row['early']:
        return 'prematuro'
    if row['fp']:
        return 'sin cruce'
    if row['hit']:
        return 'acierto'
    if row['ok']:
        return 'error ≥0,50 s'
    return 'abstención'

def latest(r):
    if not r['reader']['calls']:
        return None
    return r['reader']['calls'][int('second' in r['diag'])]

def recognition(rows):
    table = defaultdict(Counter)
    for r in rows:
        p = latest(r)
        if p:
            table[LABELS[label(r,p['at'])]][r['diag']['mode']] += 1
    return {k:dict(v) for k,v in table.items()}

def twin_results(name,rows,tag):
    by = {r['key']:r for r in rows}
    twins = []
    for seed in BANK[name][1]:
        content = json.loads((ROOT/'pares'/f'{seed}.json').read_text())
        assert content['seal']==tag
        twins.extend(content['pairs'])
    ready = [v for v in twins if v['checked']]
    for v in ready:
        assert v['equal']
        for k in ['stop','resume']:
            q = by[v[k]]['predictions']['52']['value']
            assert equivalent(v['event'],q if q and q['at']<=v['until']+1.e-7 else None),(k,v,q)
    return dict(total=len(twins),long=len(ready),identical=sum(v['equal'] for v in ready),
           answers=sum(bool(v['event']) for v in ready),waits=sum(bool(v['decision']['wait']) for v in ready),
           premature_pairs=[(v['stop'],v['resume']) for v in ready if v['event']],
           separated={k:sum(by[t['resume']]['predictions'][k]['ok'] and not by[t['stop']]['predictions'][k]['fp']
                    for t in twins) for k in ['51','52']},
           correct={k:sum(by[t['resume']]['predictions'][k]['hit'] and not by[t['stop']]['predictions'][k]['fp']
                    for t in twins) for k in ['51','52']})

def paired_mae(rows):
    # Comparación global de MAE conservando los denominadores propios en cada remuestreo.
    h = defaultdict(lambda:np.zeros(4))
    for r in rows:
        p,q = compare_pair(r)
        h[r['seed']] += [p['error'] or 0.,p['ok'],q['error'] or 0.,q['ok']]
    n = len(h)
    a,b,c,d = (np.random.default_rng(52015).multinomial(n,np.full(n,1./n),size=5000)@np.vstack(list(h.values()))).T
    return np.percentile(c/d-a/b,[2.5,97.5]).tolist()

def report(name,rows,tag):
    s = overview(rows,ARMS)
    delta = compare(rows,'52','51')
    a,b = s['51'],s['52']
    pre = [r for r in rows if r['diag']['wait']]
    t = [r['diag']['second']-r['diag']['start'] for r in pre if 'second' in r['diag']]
    fp = [r for r in rows if r['predictions']['52']['fp']]
    additions = [r for r in rows if r['diag']['route']=='adicional']
    gains,lost = [[r for r in rows if r['predictions'][j]['hit'] and not r['predictions'][k]['hit']]
                  for j,k in [('52','51'),('51','52')]]
    selected = b['ok']>a['ok'] and b['hits']>a['hits'] and b['mae']<a['mae'] and delta['maes'][1]<delta['maes'][0]
    out = dict(seal=tag,hands=len({r['seed'] for r in rows}),distinct=len({r['sha256'] for r in rows}),
        summary=s,differences=delta,mae_ci=paired_mae(rows),
        meets=bool(delta['newfp']==0 and (selected or name=='transferencia')),
        hit_gains=len(gains),hit_losses=len(lost),
        waiting=dict(n=len(pre),second=len(t),extra=float(np.median(t)) if t else None,
            reasons=dict(Counter(r['diag']['wait'] for r in pre)),
            summary=overview(pre,['51','relojes','52']) if pre else {}),
        additions=overview(additions,['52']) if additions else {},
        branches=dict(Counter(r['diag']['route'] for r in rows)),
        reasons=dict(Counter(r['diag']['why'] for r in rows if r['T'] and not r['predictions']['52']['value'])),
        confusion=recognition(rows),identical=twin_results(name,rows,tag),
        location=identity(rows),closed_location=identity([r for r in rows if r['predictions']['52']['ok']]),
        confirmed=sum(r['proof']['closed'] for r in rows),delayed=sum(r['proof']['postponed'] for r in rows),
        false_cases=[dict(key=r['key'],group=r['variant'],prior=r['predictions']['51']['fp'],
                     state=r['diag']['mode'],branch=r['diag']['route']) for r in fp])
    assert out['confirmed']==b['ok']+b['fp'] and len(pre)==out['delayed']
    return out

def categories(rows):
    yield 'total','todos',rows
    for f in ['variant','spec','rotation','glove','n','fps','width','crf','auto','smooth']:
        for v in sorted({r[f] for r in rows}):
            yield f,v,[r for r in rows if r[f]==v]
    for f in ['route','mix','wait','mode']:
        for v in sorted({r['diag'][f] for r in rows if r['diag'].get(f)}):
            yield f,v,[r for r in rows if r['diag'].get(f)==v]
    for first,last in [(0,3),(3,5),(5,8),(8,10)]:
        b = [r for r in rows if r['T'] and first<=r['T']<last]
        if b:
            yield 'T90',f'[{first}, {last})',b

def tables(banks):
    with (OUT/'Subgrupos.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w = csv.writer(f)
        w.writerow(['banco','variable','valor','lector','videos','cruces','validas','aciertos','falsos_sin_cruce',
            'prematuros','abstenciones','MAE_s','sesgo_s','validas_antes_5s','aciertos_antes_5s'])
        for name,rows in banks.items():
            for axis,value,part in categories(rows):
                for arm,p in overview(part,ARMS).items():
                    w.writerow([name,axis,value,arm,p['n'],p['yes'],p['ok'],p['hits'],p['neg_fp'],p['early'],
                        p['silent'],p['mae'],p['bias'],*p['windows']['5']])
    cases = [['banco','mano','video','sha256','simulado','guante','dedos','reflejo','giro','T90_real',
        'centro_correcto','error_centro_radios','estado_al_decidir','modalidad','espera','via','relojes','motivo',
        'primera_lectura_s','segunda_lectura_s','corte_verificado','espera_verificada','continuo','reanuda',
        'red','espacial','local','desacuerdo_local']]
    for k in ARMS:
        cases[0].extend([k+'_'+s for s in ('T90','emision','estado','error','falso')])
    wrong = [cases[0]]
    for name,rows in banks.items():
        for r in rows:
            d = r['diag']
            p = latest(r)
            site = (r['site'] or {}).get('optico',{})
            row = [name,r['seed'],r['key'],r['sha256'],r['variant'],r['glove'],r['n'],r['spec'],r['rotation'],r['T'],
                 site.get('center_ok'),site.get('relative'),LABELS[label(r,p['at'])] if p else None,
                 d['mode'],d['wait'],d['route'],d.get('mix'),d['why'],d['start']-r['start'] if 'start' in d else None,
                 d['second']-r['start'] if 'second' in d else None,r['proof']['closed'],r['proof']['postponed']]
            row.extend([p[k] if p else None for k in ('continuous','resume','age','net','local','discord')])
            for arm in ARMS:
                y = r['predictions'][arm]
                e = y['value']
                row.extend([e['t90'] if e else None,e['at']-r['start'] if e else None,outcome(y),y['error'],y['fp']])
            cases.append(row)
            if y['value'] and not y['hit']:
                wrong.append(row)
    for name,table in [('Mediciones',cases),('Errores',wrong)]:
        with (OUT/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
            csv.writer(f).writerows(table)

def main():
    tag = sealed()
    (HERE/'datos').mkdir(exist_ok=True)
    OUT.mkdir(exist_ok=True)
    groups = {k:read(k) for k in EXAMS}
    seen = set()
    for name in ('curso','control','piloto',*EXAMS):
        rows = groups[name] if name in groups else json.loads((ROOT/f'{name}-datos.json').read_text())
        ids = {v['seed'] for v in rows}
        assert not seen & ids
        seen.update(ids)
    all_reports = {}
    for name,rows in groups.items():
        q = report(name,rows,tag)
        dump(HERE/'datos'/(name+'.json'),q)
        all_reports[name] = q
        print(name,[(k,a['ok'],a['hits'],round(a['mae'],4),a['fp'],a['windows']['5']) for k,a in q['summary'].items()])
        print(q['differences'],q['identical'])
    print('Objetivo',all(r['meets'] for r in all_reports.values()))
    tables(groups)

if __name__=='__main__':
    main()
