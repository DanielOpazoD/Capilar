"""Cifras, conteos pareados, anatomía y controles de identificación."""
from collections import Counter,defaultdict
from pathlib import Path
import csv,json,sys
import numpy as np
from banco48 import OUT,ROOT,HERE,save
from examen48 import read,SETS,ARMS,sealed
from resumen47 import summarize,compare
from entrenar48 import direction

def scalar(x):
    return float(x) if np.isfinite(x) else None

def avg(x):
    return float(np.mean(x)) if len(x) else None

def median(x):
    return float(np.median(x)) if len(x) else None

def pairs(rows):
    hands = defaultdict(dict)
    for r in rows:
        hands[r['seed']][r['variant']] = r
    return list(hands.values())

def orientations(rows,arm):
    out = []
    for pair in pairs(rows):
        a,b = pair[arm],pair['inverso']
        x,y = [r['diagnostico'].get('orientacion') for r in (a,b)]
        target = direction(a)
        out.append(dict(seed=a['seed'],radial=a['radial'],single=bool(target@x>0) if x else None,
                    right=bool(target@(np.array(x)-y)>0) if x and y else None))
    def score(v):
        return dict(n=len(v),usable=sum(e['right'] is not None for e in v),right=sum(e['right'] is True for e in v),
               singles=sum(e['single'] is not None for e in v),aligned=sum(e['single'] is True for e in v))
    return dict(todos=score(out),radial=score([x for x in out if x['radial']]),
              lineal=score([x for x in out if not x['radial']]))

def intervene(rows,x,y,arm):
    truth,observed = [],[]
    states = Counter()
    for h in pairs(rows):
        p,q = [h[k]['predictions'][arm] for k in (x,y)]
        states[str(int(p['ok']))+str(int(q['ok']))]+=1
        if p['ok'] and q['ok']:
            truth.append(h[y]['T']-h[x]['T'])
            observed.append(q['value']['t90']-p['value']['t90'])
    a,b = map(np.asarray,(truth,observed))
    return dict(states=dict(states),n=len(b),abs_median=median(abs(b)),
         within_025=int(sum(abs(b)<.25)),positive=int(sum(b>0)),
         slope=float(a@b/(a@a)) if a@a>0 else None,mae=avg(abs(a-b)))

def table(rows):
    return {a:summarize(rows,a) for a in ('47','48')}

def report(rows):
    preds = [r['predictions'] for r in rows]
    sites = [r['site'] for r in rows if r['site']]
    diags = [r['diagnostico'] for r in rows]
    maps = [d['soporte'] for d in diags if 'soporte' in d]
    new = [r for r in rows if not r['predictions']['47']['value'] and r['predictions']['48']['value']]
    active = [r for r in rows if r['T'] is not None]
    silent = [r for r in active if not r['predictions']['48']['value']]
    result = dict(hands=len({r['seed'] for r in rows}),summary={a:summarize(rows,a) for a in ARMS},
          difference=compare(rows,'48','47'),ablation=compare(rows,'48','global'),
          new=summarize(new,'48'),wrong=[r['key'] for r in rows if r['predictions']['48']['fp']],
          newwrong=[r['key'] for r in rows if r['predictions']['48']['fp'] and not r['predictions']['47']['fp']],
          site=dict(n=len(sites),correct=sum(e['correct'] for e in sites),neighbor=sum(e['neighbor'] for e in sites),
               onset_mae=avg([e['onset'] for e in sites]),offset_median=median([e['distance'] for e in sites])),
          maps=len(maps),observed_median=np.median(maps,axis=0).tolist(),
          interventions=sum(bool(d.get('intervencion')) for d in diags),
          abstained=dict(Counter(r['diagnostico']['motivo'] for r in silent)),
          by={k:{str(v):table([r for r in rows if r[k]==v]) for v in sorted(set(r[k] for r in rows),key=str)}
                for k in ('group','glove','n','neighbor','spec','variant') if all(k in r for r in rows)})
    result['time'] = {str(x):table([r for r in active if x<=r['T']<y])
                           for x,y in ((0,2),(2,3),(3,4),(4,5),(5,6),(6,8),(8,10))}
    if all(r['eight'] for r in rows):
        result['eight'] = table([dict(r,predictions=r['eight']) for r in rows])
    return result

def csv_export(rows):
    OUT.mkdir(exist_ok=True,parents=True)
    with (OUT/'Mediciones48.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w = csv.writer(f)
        w.writerow(['serie','mano','video','variante','dedos','guante','brillo','T90_simulado_s',
            'T90_47_s','FP_47','T90_48_s','FP_48','prematuro_48','error_absoluto_48_s','acierto_48',
            'demora_48_s','via_48','semiancho_48_s','motivo_mapa','tejido_correcto','vecino','sha256'])
        for r in rows:
            p,q = [r['predictions'][a] for a in ('47','48')]
            x,y = [u['value'] or {} for u in (p,q)]
            site = r['site'] or {}
            w.writerow([r['source'],r['seed'],r['key'],r.get('variant',r['group']),r['n'],r['glove'],
                  r['spec'],r['T'],x.get('t90'),int(p['fp']),y.get('t90'),int(q['fp']),int(q['early']),
                  q['error'],int(q['hit']),q['late'],y.get('branch'),y.get('interval'),
                  r['diagnostico']['motivo'],site.get('correct'),site.get('neighbor'),r['sha256']])

def build(names):
    sealed()
    sets = {k:read(k) for k in names}
    total = sum(sets.values(),[])
    assert len({v['sha256'] for v in total})==len(total)
    out = {k:report(rows) for k,rows in {**sets,'total':total}.items()}
    for k in sets:
        f = ROOT/(k+'-auditado.json')
        if f.exists():
            u = json.loads(f.read_text())
            out[k]['audit'] = dict(n=len(u),cut=sum(x['corte'] for x in u),
                  perturbed=sum(x['futuro'] is not None for x in u),changed=sum(x['futuro'] is False for x in u))
    if 'espacio' in sets:
        z = sets['espacio']
        out['espacio']['orientations'] = {a:orientations(z,a) for a in ('directo','luz')}
        out['espacio']['light'] = {a:intervene(z,'directo','luz',a) for a in ('47','48')}
    if 'contraste' in sets:
        z = sets['contraste']
        out['contraste']['tempo'] = {a:intervene(z,'antes','despues',a) for a in ('47','48')}
    out['fit'] = json.loads((ROOT/'ajuste.json').read_text())
    save(ROOT/'resumen.json',out)
    if len(sets)==len(SETS):
        assert len(total)==3720
        assert all(k in out and 'audit' in out[k] for k in sets)
        dest = HERE/'datos'
        dest.mkdir(exist_ok=True)
        (dest/'Resultados48.json').write_text(json.dumps(out,ensure_ascii=False,allow_nan=False,indent=2)+'\n')
        csv_export(total)
    for k in [*sets,'total']:
        print(k,out[k]['site'],out[k]['newwrong'],out[k].get('audit'))
    if 'espacio' in sets:
        print(out['espacio']['orientations'],out['espacio']['light'])
    if 'contraste' in sets:
        print(out['contraste']['tempo'])

if __name__=='__main__':
    build(sys.argv[1:] or SETS)
