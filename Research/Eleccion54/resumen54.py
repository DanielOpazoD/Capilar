"""Informe de la versión sellada y de la primera emisión, con negativos y errores completos."""
from collections import Counter,defaultdict
import csv,json,sys
import numpy as np
from banco54 import ROOT,HERE,OUT,EXAMS,save
from examen54 import results,ARMS,sealed,overview,compare
from orden54 import tag
from candidato53 import CLOCKS
from atribucion54 import clocks

TWO = ('53','54')
DATA = HERE/'datos'

def read():
    h = tag()
    banks = {}
    for k in EXAMS:
        f = json.loads((ROOT/f'orden-{k}.json').read_text())
        assert f['seal']==h
        banks[k] = [dict(r,bank=k) for r in f['rows']]
    rows = sum(banks.values(),[])
    assert len(rows)==len({r['key'] for r in rows})==4752
    assert len({r['seed'] for r in rows})==648
    return banks

def pretty(file,data):
    file.write_text(json.dumps(data,indent=2,ensure_ascii=False,allow_nan=False)+'\n')

def scores(rows):
    items = overview(rows,TWO)
    return {k:{f:v[f] for f in ('n','yes','ok','hits','mae','fp','early','latency','windows')} for k,v in items.items()}

def add_ci(rows):
    agg = defaultdict(lambda:np.zeros(4))
    for r in rows:
        for j,k in enumerate(TWO):
            z = r['predictions'][k]
            if z['ok']:
                agg[r['seed']][j*2:j*2+2] += [z['error'],1.]
    if len(agg)<2:
        return []
    a = np.array([agg.get(s,np.zeros(4)) for s in sorted({r['seed'] for r in rows})])
    n = len(a)
    draws = np.random.default_rng(53009).multinomial(n,np.full(n,1./n),size=5000)@a
    x,c,y,d = draws[(draws[:,1]>0)&(draws[:,3]>0)].T
    return np.percentile(y/d-x/c,[2.5,97.5]).tolist()

def waits(rows):
    a = [r for r in rows if r['diag']['wait']]
    short = [r for r in a if r['diag']['route']=='intermedia']
    return dict(total=len(a),steps=sum(r['proof']['waits'] for r in a),mid=len(short),
         by_reason={k:scores([r for r in a if r['diag']['wait']==k]) for k in sorted({r['diag']['wait'] for r in a})},
         intermediate=scores(short),outcomes=dict(Counter(r['diag']['route'] for r in a)))

def report(rows):
    pos = [r for r in rows if r['T']]
    delta = compare(rows,'54','53')
    delta['selection_ci'] = add_ci(rows)
    groups = {}
    for key in ('group','variant','glove','spec','n','neighbor','profile','rotation','fps','crf'):
        groups[key] = {str(v):scores([r for r in rows if r[key]==v]) for v in sorted({r[key] for r in rows},key=str)}
    groups['T90'] = {f'{lo}–{hi}':scores([r for r in pos if lo<=r['T']<hi or hi==10 and r['T']==10.])
                     for lo,hi in [(0,2),(2,3),(3,4),(4,5),(5,6),(6,8),(8,10)]}
    adds,lost,common,wrong = [],[],[],[]
    for r in rows:
        a,b = (r['predictions'][k] for k in TWO)
        if a['ok'] and b['ok']:
            common.append(r)
        if a['ok'] and not b['ok']:
            lost.append(r)
        if b['ok'] and not a['ok']:
            adds.append(r)
        if b['fp'] or a['fp']:
            wrong.append(dict(key=r['key'],variant=r['variant'],old=a['fp'],new=b['fp'],early=b['early'],route=r['diag']['route']))
    for key in ('ok','hits','fp'):
        assert sum(x['predictions']['54']['hit' if key=='hits' else key] for x in rows)==overview(rows,TWO)['54'][key]
    return dict(hands=len({r['seed'] for r in rows}),summary=overview(rows,ARMS),delta=delta,
        gained=scores(adds),lost=scores(lost),common=scores(common),false_positives=wrong,
        added_hits=sum(r['predictions']['54']['hit'] and not r['predictions']['53']['hit'] for r in rows),
        lost_hits=sum(r['predictions']['53']['hit'] and not r['predictions']['54']['hit'] for r in rows),
        closed=sum(r['proof']['closed'] for r in rows),waiting=waits(rows),clocks=clocks(rows),
        reordered=sum(r['corrected'] for r in rows), conflicts=sum(r['conflict'] for r in rows),
        extra_cuts=sum(r['proof'].get('separate',0) for r in rows),
        repeats=sum(r['proof'].get('repeat',False) for r in rows),
        duplicates=len(rows)-len({r['sha256'] for r in rows}),
        extreme={k:sum(bool(r['predictions'][k]['ok'] and r['predictions'][k]['error']>=3.) for r in rows) for k in TWO},
        no_number=dict(Counter(r['diag']['why'] for r in pos if not r['predictions']['54']['value'])),
        route={k:scores([r for r in rows if r['diag']['route']==k]) for k in sorted({r['diag']['route'] for r in rows})},
        groups=groups)

def table(banks,stats):
    with (OUT/'Mediciones.csv').open('w',encoding='utf-8-sig',newline='') as dst:
        f = csv.writer(dst)
        f.writerow(['banco','mano','video','sha256','escena','guante','dedos','reflejo','fps','T90_simulado']+
           [k+'_'+z for k in ARMS for z in ('T90','emision_desde_retirada_real','valida','error','acierto','falso','prematura')]+
           ['via','espera','motivo','combinacion','centro','recortes_espera','emision_verificada'])
        for k,rows in banks.items():
            for r in rows:
                x = []
                for a in ARMS:
                    p = r['predictions'][a]
                    v = p['value']
                    x += [v['t90'] if v else '',v['at']-r['start'] if v else '',p['ok'],p['error'],p['hit'],p['fp'],p['early']]
                d = r['diag']
                f.writerow([k,r['seed'],r['key'],r['sha256'],r['variant'],r['glove'],r['n'],r['spec'],r['fps'],r['T']]+x+
                    [d['route'],d['wait'],d['why'],d.get('mix'),r['reader']['anchor'],r['proof']['waits'],r['proof']['closed']])
    with (OUT/'Mediciones.csv').open(encoding='utf-8-sig',newline='') as f, (OUT/'Errores.csv').open('w',encoding='utf-8-sig',newline='') as q:
        rows = csv.DictReader(f)
        w = csv.DictWriter(q,fieldnames=rows.fieldnames)
        w.writeheader()
        for row in rows:
            if row['54_T90'] and row['54_acierto']=='False':
                w.writerow(row)
    with (OUT/'Decisiones.csv').open('w',encoding='utf-8-sig',newline='') as dst:
        f = csv.writer(dst)
        f.writerow(['banco','mano','video','visita','desde_retirada_estimada','accion','razon','experto','apoyo_cierre','confianza_actual','ganancia','rescate','sectores','nuevos_cuadros',*CLOCKS]+['peso_inicial_'+k for k in CLOCKS]+['mezcla_53','malla','apoyo_malla','peso_malla','tiempo_propuesto','confianza_ampliacion'])
        for k,rows in banks.items():
            for r in rows:
                m = r['reader']
                for step in r['diag']['trail']:
                    j = step['index']
                    u,p = m['trust'][j],m['calls'][j]
                    w = u['witness']
                    a = m['selection'][j]
                    f.writerow([k,r['seed'],r['key'],j+1,p['span'],step['action'],step['reason'],step['expert'],u['accept'],
                             u['confidence'],u['change'],u['worth'],w['since']['votes'] if w else None,u['fresh'] if j else None,
                             *u['t'],u['phase'][0],*u['council']['weights'],*a['times'][-2:],a['visible'],a['weight'],a['time'],a['support']])
    with (OUT/'Subgrupos.csv').open('w',encoding='utf-8-sig',newline='') as dst:
        f = csv.writer(dst)
        f.writerow(['banco','variable','grupo','lector','videos','con_cruce','validas','aciertos','MAE','falsos','prematuros','aciertos_antes_de_5_s_extra'])
        for k,d in stats.items():
            for field,groups in d['groups'].items():
                for name,pair in groups.items():
                    for reader,v in pair.items():
                        f.writerow([k,field,name,reader,*[v[x] for x in ('n','yes','ok','hits','mae','fp','early')],v['windows']['5'][1]])

def main():
    banks = read()
    DATA.mkdir(exist_ok=True)
    OUT.mkdir(exist_ok=True)
    h = sealed()
    raw = {}
    for k,rows in banks.items():
        a = results(k,h)
        raw[k] = dict(summary=overview(a,ARMS),delta=compare(a,'54','53'),
            changes=[dict(key=r['key'],old=r['predictions']['sellado'],fixed=r['predictions']['54'])
                     for r in rows if r['corrected']])
        for orig,r in zip(a,rows,strict=True):
            assert orig['predictions']['54']==r['predictions']['sellado']
            assert orig['predictions']['53']==r['predictions']['53']
            assert bool(r['proof']['closed'])==bool(r['predictions']['54']['value'])
    pretty(DATA/'Original.json',dict(seal=h,banks=raw))
    stats = {k:report(rows) for k,rows in banks.items()}
    pretty(DATA/'Resultados.json',dict(seal=h,order=tag(),banks=stats))
    if 'replica' in sys.argv:
        from revisar54 import replicas
        extra = replicas()
        replica = {k:report(rows) for k,rows in extra.items()}
        pretty(DATA/'Replica.json',dict(order=tag(),banks=replica))
        banks.update(extra)
        stats.update(replica)
    table(banks,stats)
    with (OUT/'Relojes.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w = csv.writer(f)
        w.writerow(['banco','lector','validas_comunes_con_mapa','aciertos','error_medio'])
        for k,item in stats.items():
            for clock,p in item['clocks'].get('scores',{}).items():
                w.writerow([k,clock,p['n'],p['hits'],p['mae']])
    if (ROOT/'placebo.json').exists():
        a = json.loads((ROOT/'placebo.json').read_text())
        assert a['seal']==h
        assert set(r['key'] for r in a['rows'])=={r['key'] for k in EXAMS for r in banks[k] if r['diag']['wait']}
        with (OUT/'Placebos.csv').open('w',encoding='utf-8-sig',newline='') as f:
            w = csv.DictWriter(f,fieldnames=a['rows'][0].keys())
            w.writeheader()
            w.writerows(a['rows'])
        pretty(DATA/'Placebos.json',dict(n=len(a['rows']),counts={k:sum(x[k] for x in a['rows']) for k in ('flat','shine','original','seen')}))
    for k,t in stats.items():
        print(k,[(n,v['ok'],v['hits'],v['fp'],v['mae']) for n,v in t['summary'].items()])

if __name__=='__main__':
    main()
