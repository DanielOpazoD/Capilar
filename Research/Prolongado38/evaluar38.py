"""Evaluación pareada por familia. Separar error temporal, cobertura y salidas sin cruce."""
from collections import Counter,defaultdict
import csv
import json
import sys
import numpy as np
from banco38 import ROOT,MARGINS
from lecturas38 import read
from politica38 import policy,decision,constant
from fijar37 import save

ARMS = ('37','38','confirmado')
EXTRA = ('fijo_suma','fraccion','fase','comprimido')
WINDOWS = {k:[f'{k}_{v:g}' for v in MARGINS] for k in ('t90','t99')}


def evaluate(bank):
    p = policy()
    for r,b,v in read(bank):
        out = decision(b,v,p)
        strict = decision(b,v,p,require=True)
        assert ('final' in b)==('final' in out)
        assert 'final' not in strict or strict['final']==out['final']
        flag = ('límite' if r['reason']=='límite 40 s' else r['kind'] if not r['T'] else
                'antes' if r['duration']<r['T'] else 'observable')
        values = {'37':b.get('final'),'38':out.get('final'),'confirmado':strict.get('final')}
        if v:
            values.update(fijo_suma=constant(b['final'],v,p),fraccion=v['fraction'],
                          fase=v['phase_history'],comprimido=v['compact'])
        yield dict(r,**values,bank=bank,flag=flag,action=out['route'],limit=v.get('end'),
                   warning=out.get('warning'),radius=out.get('radius'),weight=out.get('weight'))


def stats(rows,k):
    hits = [r for r in rows if r.get(k) is not None]
    err = np.array([r[k]-r['T'] for r in hits])
    abs_err = abs(err)
    ok = abs_err<.50
    return dict(measured=len(hits),n=len(rows),clips=len({r['key'] for r in hits}),
                hits=int(ok.sum()),hit_clips=len({r['key'] for r,m in zip(hits,ok) if m}),
                coverage=len(hits)/len(rows) if rows else None,
                accuracy=float(ok.mean()) if hits else None,
                mae=float(abs_err.mean()) if hits else None,
                bias=float(err.mean()) if hits else None,
                median=float(np.median(abs_err)) if hits else None,
                p90=float(np.quantile(abs_err,.90)) if hits else None,
                over1=int((abs_err>=1.).sum()),early=int((err<=-.5).sum()),late=int((err>=.5).sum()))


def table(rows,arms=ARMS):
    return {k:stats(rows,k) for k in arms}


def bootstrap(rows):
    observed = [r for r in rows if r['38'] is not None]
    grp = {g:i for i,g in enumerate(sorted({r['group'] for r in rows}))}
    if not grp or not observed:
        return None
    totals = np.zeros((len(grp),5))
    for r in rows:
        i = grp[r['group']]
        totals[i,0] += 1.
        if r['38'] is not None:
            a,b = abs(r['37']-r['T']),abs(r['38']-r['T'])
            totals[i,1:] += (1.,b-a,int(b<.50)-int(a<.50),float(b<a))
    # Se remuestrea la mano completa, incluso si no aportó ninguna cifra.
    rng = np.random.default_rng(38407)
    ids = rng.integers(0,len(grp),size=(5000,len(grp)))
    n,count,e,h,wins = np.vstack((totals.sum(0),totals[ids].sum(1))).T
    def limits(v):
        b = v[1:][np.isfinite(v[1:])]
        return dict(delta=float(v[0]),ci95=np.quantile(b,[.025,.975]).tolist(),replicates=len(b))
    with np.errstate(invalid='ignore',divide='ignore'):
        return dict(mae=limits(e/count),accuracy_pp=limits(100*h/count),hits_per100=limits(100*h/n),
                    smaller=int(wins[0]),equal=sum(r['38']==r['37'] for r in observed),
                    hands=len(grp),with_number=len({r['group'] for r in observed}))


def safety(rows):
    def counts(data):
        return dict(cuts=len(data),files=len({r['key'] for r in data}),hands=len({r['group'] for r in data}))
    def outcome(items):
        result = dict(tested=counts(items))
        for k in ARMS:
            subset = [r for r in items if r[k] is not None]
            result[k] = dict(counts(subset),added=sum(r['37'] is None for r in subset))
        return result
    bad = [r for r in rows if r['flag'] in ('antes','incompleto','control')]
    return dict(all=outcome(bad),**{f:outcome([r for r in bad if r['flag']==f])
                                   for f in ('antes','incompleto','control')},
                events=[{k:r[k] for k in ('bank','group','flag','label','T','duration',*ARMS)} for r in bad if r['37'] is not None])


def stability(rows):
    output = {}
    for first,last in [('t90_1','t99_4.5'),('t90_3','t90_4.5'),('t99_1','t99_4.5')]:
        group = defaultdict(dict)
        for r in rows:
            if r['label'] in (first,last) and r['38'] is not None:
                group[r['key']][r['label']] = r
        complete = [z for z in group.values() if len(z)==2]
        result = {}
        for arm in ('37','38'):
            drift = [abs(z[first][arm]-z[last][arm]) for z in complete]
            slope = [d/(z[last]['duration']-z[first]['duration']) for z,d in zip(complete,drift)]
            result[arm] = dict(n=len(drift),median=float(np.median(drift)) if drift else None,
                               p90=float(np.quantile(drift,.90)) if drift else None,
                               slope=float(np.median(slope)) if slope else None)
        output[first+'_'+last] = result
    return output


def window(data,ref):
    planned = [r for r in data if r['label'] in WINDOWS[ref] and r['T']>10.]
    rows = [r for r in planned if r['flag']=='observable']
    readings = [r for r in rows if r['38'] is not None]
    yes = [r for r in rows if r['confirmado'] is not None]
    split = {'10a12':lambda r:r['T']<=12.,'12a14':lambda r:12.<r['T']<=14.,
             'mas14':lambda r:r['T']>14.,'guante':lambda r:r['glove'],
             'sinGuante':lambda r:not r['glove'],'intenso':lambda r:r['intense'],
             'tres':lambda r:r['fingers']==3,'vecino':lambda r:r['neighbor'],
             'mixta':lambda r:r['mixed'],'nudo':lambda r:r.get('common',False)}
    return dict(planned=len(planned),absent=len(planned)-len(rows),
                pooled=table(rows,ARMS+EXTRA),paired=bootstrap(rows),
                windows={k:table([r for r in rows if r['label']==k]) for k in WINDOWS[ref]},
                by_group={k:table([r for r in rows if fn(r)]) for k,fn in split.items()},
                confirmed_pairs=table(yes,('37','38')),actions=dict(Counter(r['action'] for r in rows)),
                support_after_21=sum(r['limit']>21.25 for r in readings),
                within_band=sum(abs(r['38']-r['T'])<=r['radius'] for r in readings),
                median_radius=float(np.median([r['radius'] for r in readings])) if readings else None)


def report(rows):
    visible = [r for r in rows if r['flag']=='observable']
    long = [r for r in visible if r['T']>10.]
    regular = [r for r in visible if 0.<r['T']<=10. and r['label'].startswith(('t90_','t99_'))]
    result = dict(safety=safety(rows),clips=len({r['key'] for r in rows}),hands=len({r['group'] for r in rows}),
                  cuts=len(rows),flags=dict(Counter(r['flag'] for r in rows)),
                  stability=stability(long),
                  short=table([r for r in regular if r['T']<=8.]),
                  middle=table([r for r in regular if r['T']>8.]))
    for ref in WINDOWS:
        result[ref] = window(rows,ref)
    for lab in ('fijo','azar'):
        result[lab] = table([r for r in long if r['label']==lab],ARMS+EXTRA)
    return result


def main():
    data = list(evaluate('examen'))
    stress = list(evaluate('reto'))
    all_rows = data+stress
    assert len(data)==760*9 and len(stress)==240*3
    assert len({(r['key'],r['label']) for r in all_rows})==len(all_rows)
    result = report(data)
    result['stress'] = safety(stress)
    result['all_safety'] = safety(all_rows)
    result['total'] = dict(cuts=len(all_rows),hands=len({r['group'] for r in all_rows}),
                           files=len({r['key'] for r in all_rows}))
    save(ROOT/'resultado.json',result)
    cols = ['bank','group','key','kind','label','T','rest','duration','limit','flag','glove','fingers',
            'neighbor','intense','mixed','common','action','weight','warning','radius',*ARMS,*EXTRA]
    with (ROOT/'resultado.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=cols,extrasaction='ignore')
        writer.writeheader()
        writer.writerows(all_rows)


if __name__=='__main__':
    if '--historico' in sys.argv:
        save(ROOT/'historico.json',report(list(evaluate('examen37'))))
    else:
        main()
