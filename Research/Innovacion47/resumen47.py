"""Resultados por mano. El denominador de cobertura incluye toda abstención."""
import json
import numpy as np
from collections import defaultdict
from banco47 import ROOT,save,EXAM
from examen47 import BANKS,ARMS
from auditar47 import read_trace,agreement
from resumen46 import summarize,mean,median

def read(name):
    return json.loads((BANKS[name][0]/'resultados.json').read_text())

def compare(items,arm,control='46'):
    data = defaultdict(lambda:np.zeros(12))
    common = []
    for r in items:
        p,q = (r['predictions'][k] for k in [control,arm])
        def score(x):
            return np.array([x['ok'],x['hit'],x['ok'] and x['late']<5.,
               x['hit'] and x['late']<5.,x['fp'] and not x['early'],x['early']],dtype=float)
        z = data[r['seed']]
        z[:6] += score(q)-score(p)
        if p['ok'] and q['ok']:
            common.append((p['error'],q['error']))
            z[6] += q['error']-p['error']
            z[7] += 1
        z[8:] += [int(q['ok'] and not p['ok']),int(p['ok'] and not q['ok']),
                   int(q['fp'] and not p['fp']),int(p['fp'] and not q['fp'])]
    a = np.stack(list(data.values()))
    total = a.sum(0)
    n = len(a)
    rng = np.random.default_rng(47009)
    draws = rng.multinomial(n,np.full(n,1./n),size=5000)@a
    ci = np.percentile(draws,[2.5,97.5],axis=0).T
    mae = draws[draws[:,7]>0,6]/draws[draws[:,7]>0,7]
    delta = {k:dict(change=int(total[i]),ci=ci[i].tolist())
             for i,k in enumerate(('confirmadas','aciertos','rapidas','aciertos_rapidos','negativas','prematuras'))}
    return dict(common=len(common),maes=np.mean(common,0).tolist() if common else [],
       mae_ci=np.percentile(mae,[2.5,97.5]).tolist() if len(mae) else [],delta=delta,
       gained=int(total[8]),lost=int(total[9]),newfp=int(total[10]),avoided=int(total[11]))

def quality(items):
    out = {}
    for k in ('1','2','4'):
        u = [r['forecast_metrics'][k] for r in items if k in r['forecast_metrics']]
        if not u:
            continue
        out[k] = dict(videos=len(u),exposures=sum(p['n'] for p in u),
              mae=np.mean([v['mae'] for v in u],0).tolist(),crps=np.mean([v['crps'] for v in u],0).tolist(),
              coverage=mean([v['coverage'] for v in u]),width=mean([v['width'] for v in u]))
    return out

def scores(items):
    d = dict(summary={k:summarize(items,k) for k in ARMS},differences={k:compare(items,k) for k in ARMS if k!='46'},
             ablation=compare(items,'47','sin'),quality=quality(items))
    d['strata'] = {}
    for k in ('group','glove','n','band','neighbor'):
        for key in sorted({r[k] for r in items}):
            a = [v for v in items if v[k]==key]
            d['strata'][f'{k}_{key}'] = {m:summarize(a,m) for m in ('46','47','47B')}
    d['by_group'] = {g:quality([r for r in items if r['group']==g]) for g in sorted({r['group'] for r in items})}
    return d

def paired(items):
    hands = defaultdict(dict)
    for r in items:
        hands[r['seed']][r['group']] = r
    pairs = {}
    for g in ('frontera','retoma','normal'):
        a = [row for row in hands.values() if g in row]
        pairs[g] = {}
        for k in ARMS:
            p = [r[g]['predictions'][k] for r in a]
            neg = [r['parcial']['predictions'][k]['fp'] for r in a]
            solo = [u for u,f in zip(p,neg,strict=True) if u['ok'] and not f]
            pairs[g][k] = dict(n=len(a),correct=len(solo),both=sum(u['ok'] and f for u,f in zip(p,neg,strict=True)),
                     hit=sum(u['hit'] for u in solo),hit5=sum(u['hit'] and u['late']<5 for u in solo),
                     wrong=sum(neg),both_silent=sum(not u['value'] and not f for u,f in zip(p,neg,strict=True)))
    return pairs

def separation(items):
    """Medir evidencia de avance a plazo fijo. Nunca sustituir un faltante por cero."""
    rmap = {r['key']:r for r in items}
    common = json.loads((EXAM/'pixeles.json').read_text())
    by = defaultdict(list)
    checks = count = 0
    for pair in common:
        a,b = [rmap[pair[k]] for k in ('first','second')]
        end = pair['end']
        tx,ty = [read_trace(EXAM,x['key']) for x in (a,b)]
        one,two = [[v for v in q if v['at']<=end+1.e-7] for q in (tx,ty)]
        assert agreement(one,two),a['seed']
        count += len(one)
        for k in ('47','47B'):
            values = [x['predictions'][k]['value'] for x in (a,b)]
            early = [x if x and x['at']<=end else None for x in values]
            assert agreement(*early)
            checks += int(early[0] is not None)
        time = np.floor((end+5.)*2.)/2.
        v,w = [next((s for s in u if s['at']==time),None) for u in (tx,ty)]
        if v and w:
            by[b['group']].append([[q['movement_score'],q['crossing_score'],
                1.-q['estimated_deficit'],q['resumed_score']] for q in (v,w)])
    out = {}
    for k,vals in by.items():
        a,b = np.transpose(vals,(1,0,2))
        diff = b[:,None,:]-a[None,:,:]
        win = (diff>0)+.5*(diff==0)
        out[k] = dict(n=len(vals),auc=win.mean((0,1)).tolist(),ordered=((b>a)+.5*(b==a)).mean(0).tolist())
    return dict(identical_frames=sum(k['n'] for k in common),verified_pairs=len(common),same_steps=count,
                common_early=checks,after=out)

def compile_results():
    total = {}
    for name in BANKS:
        data = read(name)
        total[name] = scores(data)
        if name=='examen':
            total[name].update(pairs=paired(data),separation=separation(data))
        file = BANKS[name][0]/'auditoria.json'
        if file.exists():
            a = json.loads(file.read_text())
            audit = {}
            for k in ('47','47B'):
                v = [r for r in a if r['arm']==k]
                audit[k] = dict(n=len(v),cut=sum(r['cut'] for r in v),trace=sum(r['history'] for r in v),
                    correct=sum(r['site']['correct'] for r in v),neighbor=sum(r['site']['neighbor'] for r in v),
                    altered=sum(r['tail'] is not None for r in v),tail=sum(bool(r['tail']) for r in v))
            total[name]['audit'] = audit
    save(ROOT/'resumen.json',total)
    return total

if __name__=='__main__':
    d = compile_results()
    print(d['examen']['separation'])
    for k in BANKS:
        for name in ('47','47B'):
            r = d[k]['differences'][name]
            print(k,name,r['mae_ci'],r['delta']['confirmadas'],r['delta']['aciertos'],r['newfp'])
