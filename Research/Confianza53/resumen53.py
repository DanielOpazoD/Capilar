"""Desenlaces de selección, error y tiempo. Las unidades de remuestreo son manos completas."""
import csv,json
from collections import Counter,defaultdict
import numpy as np
from banco53 import HERE,ROOT,BANK,OUT,save
from examen53 import sealed,results,ALL
from evaluar53 import ARMS,overview,compare
from candidato53 import CLOCKS
from corregir53 import revised,tag as fixed_tag

TWO = ('52','53')
DATA = HERE/'datos'
def read():
    tag = sealed()
    h = fixed_tag()
    banks = {k:[dict(r,bank=k) for r in revised(k,results(k,tag),h)] for k in ALL}
    a = sum(banks.values(),[])
    assert len(a)==len({x['key'] for x in a})==6016
    assert len({x['seed'] for x in a})==904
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

def clocks(rows):
    # Fijar exactamente la misma visita y selección para todos los relojes.
    errs = []
    for r in rows:
        v = r['predictions']['53']
        if not v['ok'] or 'index' not in r['diag']:
            continue
        j = r['diag']['index']
        u = r['reader']['trust'][j]
        t = u['t']+[u['phase'][0]]
        p = r['reader']['calls'][j]
        span = p['at']-v['value']['onset']
        cand = np.clip(t,.01,span)
        e = abs(cand-r['T'])
        errs.append([*e,e[u['council']['first']],v['error'],e.min()])
    if not errs:
        return {}
    return {k:dict(n=len(x),mae=float(np.mean(x)),hits=int((x<.5).sum()))
           for k,x in zip([*CLOCKS,'primero','mezcla','mejor retrospectivo'],np.array(errs).T,strict=True)}

def report(rows):
    pos = [r for r in rows if r['T']]
    delta = compare(rows,'53','52')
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
        assert sum(x['predictions']['53']['hit' if key=='hits' else key] for x in rows)==overview(rows,TWO)['53'][key]
    return dict(hands=len({r['seed'] for r in rows}),summary=overview(rows,ARMS),delta=delta,
        gained=scores(adds),lost=scores(lost),common=scores(common),false_positives=wrong,
        added_hits=sum(r['predictions']['53']['hit'] and not r['predictions']['52']['hit'] for r in rows),
        lost_hits=sum(r['predictions']['52']['hit'] and not r['predictions']['53']['hit'] for r in rows),
        closed=sum(r['proof']['closed'] for r in rows),waiting=waits(rows),clocks=clocks(rows),
        no_number=dict(Counter(r['diag']['why'] for r in pos if not r['predictions']['53']['value'])),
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
            if row['53_T90'] and row['53_acierto']=='False':
                w.writerow(row)
    with (OUT/'Decisiones.csv').open('w',encoding='utf-8-sig',newline='') as dst:
        f = csv.writer(dst)
        f.writerow(['banco','mano','video','visita','desde_retirada_estimada','accion','razon','experto','apoyo_cierre','confianza_actual','ganancia','rescate','sectores','nuevos_cuadros',*CLOCKS]+['peso_'+k for k in CLOCKS])
        for k,rows in banks.items():
            for r in rows:
                m = r['reader']
                for step in r['diag']['trail']:
                    j = step['index']
                    u,p = m['trust'][j],m['calls'][j]
                    w = u['witness']
                    f.writerow([k,r['seed'],r['key'],j+1,p['span'],step['action'],step['reason'],step['expert'],u['accept'],
                             u['confidence'],u['change'],u['worth'],w['since']['votes'] if w else None,u['fresh'] if j else None,
                             *u['t'],u['phase'][0],*u['council']['weights']])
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
    stats = {k:report(rows) for k,rows in banks.items()}
    DATA.mkdir(exist_ok=True)
    OUT.mkdir(exist_ok=True)
    tag = sealed()
    raw = {}
    for k,rows in banks.items():
        a = results(k,tag)
        raw[k] = dict(summary=overview(a,ARMS),delta=compare(a,'53','52'),
            changes=[dict(key=orig['key'],old=orig['predictions']['53'],fixed=fix['predictions']['53'])
                     for orig,fix in zip(a,rows,strict=True) if orig['predictions']['53']!=fix['predictions']['53']],
            failed=[r['key'] for r in a if 'incident' in r['proof']])
    pretty(DATA/'Original.json',dict(seal=tag,banks=raw))
    pretty(DATA/'Resultados.json',dict(seal=tag,order=fixed_tag(),banks=stats))
    pretty(DATA/'Entrenamiento.json',json.loads((ROOT/'aprendizaje.json').read_text()))
    table(banks,stats)
    for k,d in stats.items():
        print(k,[(name,v['ok'],v['hits'],v['fp'],v['mae'],v['windows']['5']) for name,v in d['summary'].items()])
        print(d['delta'])

if __name__=='__main__':
    main()
