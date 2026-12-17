"""Informe reproducible. Cada denominador representa videos o manos, nunca visitas."""
from collections import Counter, defaultdict
import csv
import json
import numpy as np
from banco45 import ROOT,BANK,save
from examen45 import MODES,HERE,metrics,compare,score
from politica45 import config,decide,SLOW
from examenB45 import fingerprint,isolated

OUT = HERE.parents[2]/'outputs/Capilar-45'
LIMITS = (1,3,4.5,5,10)
PRIMARY = ('44','45')
EXTRA = ('45B','45C')


def get(file):
    return json.loads((ROOT/(file+'.json')).read_text())


def groups(rows):
    splits = dict(total=rows)
    for name in ('normal','retoma','frontera','parcial','control'):
        splits[name] = [r for r in rows if r['group']==name]
    for k in (88,89,90,91):
        splits[str(k)] = [r for r in rows if r['group'] in ('parcial','frontera') and
                          round(100*(1.-r['level']))==k]
    splits.update(guante=[r for r in rows if r['glove']],piel=[r for r in rows if not r['glove']],
                  varios=[r for r in rows if r['n']>1],largo=[r for r in rows if (r['T'] or 0.)>18.])
    if all(r['group'] in ('parcial','frontera') for r in rows):
        by_seed = defaultdict(dict)
        for r in rows:
            by_seed[r['seed']][r['group']] = round(100*(1.-r['level']))
        for below in (88,89):
            for above in (90,91):
                splits[f'{below}_{above}'] = [r for r in rows if
                     by_seed[r['seed']]=={'parcial':below,'frontera':above}]
    return {k:v for k,v in splits.items() if v}


def outcomes(rows,m,limit=None):
    # metrics tolera 1e-7 en plazos inclusivos. En el estricto se filtra
    # explícitamente a <5, sin tolerancia ni redondeo a la tasa de cuadros.
    if limit==5:
        masked = []
        for r in rows:
            x = r['predictions'][m]
            row = dict(r,predictions={m:dict(x,ok=x['ok'] and x['late']<5.)})
            masked.append(row)
        out = metrics(masked,m)
    else:
        out = metrics(rows,m,limit)
    pos = [r['predictions'][m] for r in rows if r['predictions'][m]['ok']]
    err = [x['error'] for x in pos if limit is None or x['late']<=limit and (limit!=5 or x['late']<5)]
    assert len(err)==out['accepted']
    out.update(p90=float(np.quantile(err,.9)) if err else None,
          negative_fp=sum(bool(not r['T'] and r['predictions'][m]['fp']) for r in rows),
          severe=sum(x>=3. for x in err))
    if limit is not None:
        # Los videos sin cruce nunca tienen un tiempo "tras el T90".
        full = metrics(rows,m)
        for field in ('fp','fp_hands','wrong_state'):
            out[field] = full[field]
    return out


def stats(rows,modes):
    return {k:{m:outcomes(sub,m) for m in modes} for k,sub in groups(rows).items()}


def clocks(rows,modes):
    return {str(k):{m:outcomes(rows,m,k) for m in modes} for k in LIMITS}


def matched(rows,modes):
    families = defaultdict(dict)
    for r in rows:
        families[r['seed']][r['group']] = r
    counts = {k:{m:Counter(correct=0,both=0,none=0,reversed=0,early=0) for m in modes}
              for k in ('frontera','normal','retoma')}
    ranks = defaultdict(list)
    for family in families.values():
        below = family['parcial']
        for group in counts:
            if group not in family:
                continue
            above = family[group]
            for m in modes:
                x,y = below['predictions'][m],above['predictions'][m]
                key = ('early' if y['early'] else 'both' if x['fp'] and y['ok'] else
                       'correct' if y['ok'] else 'reversed' if x['fp'] else 'none')
                counts[group][m][key] += 1
        f = family['frontera']
        a,b = [{x['at']:x for x in r['evidence']} for r in (f,below)]
        times = set(a)&set(b)
        if not times or max(times)<f['start']+max(f['T'],below['stop']+below['ramp'])+1.:
            continue
        i = max(times)
        for k,sign in (('score',1.),('now',-1.),('contrast',1.),('ratio',-1.)):
            if a[i].get(k) is not None and b[i].get(k) is not None:
                ranks[k].append(sign*(a[i][k]-b[i][k]))
    counts = {k:v for k,v in counts.items() if any(sum(x.values()) for x in v.values())}
    return dict(pairs=counts,ordering={k:dict(n=len(v),correct=sum(a>0 for a in v),
                tied=sum(a==0 for a in v)) for k,v in ranks.items()})


def prefix(name,rows):
    x = {r['key']:r for r in rows}
    checks = get(name+'/pixeles')
    totals = Counter(ticks=0,same=0,decisions=0,early=0)
    for pair in checks:
        a,b = x[pair['a']],x[pair['b']]
        end = pair['end']
        p,q = (v['predictions']['45'] for v in (a,b))
        i,j = [[s for s in z['trace'] if s[0]<=end+1.e-7] for z in (p,q)]
        def closed(z):
            v = z['value']
            if v and v['at']<=end+1.e-7:
                return [v[k] for k in ('at','onset','contact','branch')]+[round(v['t90'],4)]
        totals.update(ticks=len(i),same=int(i==j),decisions=int(closed(p)==closed(q)),
            early=int(any(closed(u) and u['fp'] for u in (p,q))))
    return dict(n=len(checks),frames=sum(s['frames'] for s in checks),**totals)


def audit(name,rows,m,partial):
    if partial and not (ROOT/name/'auditoria.json').exists():
        return {}
    results = [r for r in get(name+'/auditoria') if r.get('model','45')==m]
    emitted = {r['key'] for r in rows if r['predictions'][m]['value']}
    assert len(emitted)==len(results) and emitted=={r['key'] for r in results}
    return dict(n=len(results),matches=sum(r['matches'] for r in results),
            shortened=sum(r['shortened'] for r in results),tail=sum(r['tail'] for r in results),
            correct=sum(r['identity']['correct'] for r in results),
            neighbor=sum(r['identity']['neighbor'] for r in results),
            max_t=max((r['max_t'] or 0. for r in results),default=0.),
            onset=float(np.median([r['identity']['onset'] for r in results])) if results else None)


def historical(name):
    cfg = config()
    rows = []
    for s in get(name):
        old = s['original']
        z = decide(old,s['views'],cfg)
        r = s['r']
        rows.append(dict(r,predictions={'44':isolated(old,r),'45':isolated(z,r)}))
    return {m:outcomes(rows,m) for m in PRIMARY}


def dataset(name):
    return get(name+('/variante' if name=='gradual' else '/resultados'))


def save_cases(rows):
    header = ['serie','mano_simulada','archivo','grupo','meseta_porcentaje','guante','dedos','motor',
            'retirada_s','T90_real_s','T90_estimado_s','confirmacion_s','tras_T90_s','error_absoluto_s',
            'emitio_tras_cruce','error_menor_05','falso_positivo','prematuro','semiancho_s','via','motivo']
    with (OUT/'Mediciones45.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer = csv.writer(f,delimiter=';')
        writer.writerow(header)
        for r in rows:
            level = round(100*(1.-r['level'])) if r['group'] in ('parcial','frontera') else None
            for m,p in r['predictions'].items():
                e = p['value'] or {}
                v = [r['bank'],r['seed'],r['key'],r['group'],level,int(r['glove']),r['n'],m,r['start'],
                  r['T'],e.get('t90'),e.get('at'),p['late'],p['error'],int(p['ok']),int(p['hit']),
                  int(p['fp']),int(p['early']),e.get('interval'),e.get('branch'),p['reason']]
                writer.writerow([str(round(x,6)).replace('.',',') if isinstance(x,float) else x for x in v])


def ablation(rows):
    sub = [r for r in rows if r['predictions']['45']['ok']]
    clocks = {k:[abs(r['controls'][k]-r['T']) for r in sub] for k in ('tiempo','color','optica')}
    return {k:dict(n=len(a),hits=sum(x<.5 for x in a),mae=float(np.mean(a))) for k,a in clocks.items()}


def section(rows,modes):
    direct = {k:matched(sub,modes)['pairs']['frontera'] for k,sub in groups(rows).items() if '_' in k}
    return dict(metrics=stats(rows,modes),windows=clocks(rows,modes),direct=direct,**matched(rows,modes),
       compare={m:compare(rows,'44',m) for m in modes if m!='44'},
       failures=[dict(seed=r['seed'],bank=r['bank'],group=r['group'],level=r['level'],reader=m,
                      at=r['predictions'][m]['value']['at'],branch=r['predictions'][m]['value']['branch'])
                 for r in rows for m in modes if r['predictions'][m]['fp']])


def report(partial=False):
    fingerprint()
    arms = {}
    allrows = []
    for name in BANK:
        rows = dataset(name)
        allrows.extend(rows)
        modes = MODES+(EXTRA if name=='gradual' else ())
        sub = section(rows,modes)
        sub.update(prefix=prefix(name,rows),audit={m:audit(name,rows,m,partial)
                    for m in modes if m in ('45',*EXTRA)})
        if name=='gradual':
            sub.update(controls=ablation(rows),versus45B=compare(rows,'45','45B'))
        arms[name] = sub
    out = dict(total=section(allrows,MODES),**arms,training=get('modelos/entrenamiento'),
        past={k:historical(k) for k in ('pliegues','calibracion','breves')},
        calibration=config()['calibration'])
    from examenE45 import check
    check()
    challenge = []
    modes = ('44','45','45B','sin_huella','45D')
    for name in ('umbral','replica','final'):
        if partial and not (ROOT/name/'resultados.json').exists():
            continue
        rows = dataset(name)
        extra = ('45E',) if name=='final' else ()
        sub = section(rows,modes+extra)
        sub.update(prefix=prefix(name,rows),audit={m:audit(name,rows,m,partial)
                   for m in ('45','45B','45D')+extra})
        if extra:
            sub['vsD'] = compare(rows,'45D','45E')
            sub['vsB'] = compare(rows,'45B','45E')
        out[name] = sub
        challenge.extend(rows)
    if challenge:
        out['frontera'] = section(challenge,modes)
        out['frontera']['vsB'] = compare(challenge,'45B','45D')
    if not partial:
        assert len(challenge)==960 and len({r['seed'] for r in allrows+challenge})==672
        OUT.mkdir(exist_ok=True,parents=True)
        save_cases(allrows+challenge)
        save(ROOT/'Resultados45.json',out)
        save(OUT/'Resultados45.json',out)
    return out


if __name__=='__main__':
    import sys
    quick = '--parcial' in sys.argv
    out = report(quick)
    if quick:
        save(ROOT/'parcial.json',out)
    for name in ('total','brusca','gradual','frontera','final'):
        if name not in out:
            continue
        print(name)
        sub = out[name]
        for k,z in sub['metrics']['total'].items():
            print(k,*(z[x] for x in ('accepted','hits','fp','early','mae','wait','severe')))
        print(sub.get('prefix'),sub.get('audit'))
