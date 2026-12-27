"""Informe pareado. Unidad de remuestreo y de agrupación de alarmas por mano."""
from collections import Counter
import csv
import json
import sys
import numpy as np

from banco37 import ROOT, EXTRA
from combinar37 import read
from politica37 import decision, policy
import politica36
from fijar37 import save

ARMS = ('36', '37', 'estricto', 'simple', 'sin_reposo')
MAIN = ('36', '37', 'estricto')
BANKS = ('examen','mesetaTest','tension')
WINDOWS = {k:[f'{k}_{d:g}' for d in EXTRA] for k in ('t90','t99')}


def evaluate(bank):
    p = policy()
    for row,q,z in read(bank):
        base = politica36.decision(q, politica36.load())
        extra = decision(q,z,p)
        choices = {'36':base, '37':extra,
                   'estricto':decision(q,z,p,'estricto'),
                   'simple':politica36.decision(q,dict(politica36.load(),limit=.85)),
                   'sin_reposo':decision(q,z,p,'sin_reposo')}
        output = {k:v.get('final') for k,v in choices.items()}
        if output['36'] is not None:
            assert output['36'] == output['37'] == output['estricto']
        if output['estricto'] is not None:
            assert output['estricto'] == output['37']
        flag = ('límite' if row['reason']=='límite 40 s' else
                row['kind'] if not row['T'] else
                'antes' if row['duration'] < row['T'] else 'observable')
        yield dict(row,bank=bank,flag=flag,via=extra['route'],
                   reason37=extra.get('reason',''),status36=base['status'],
                   radius=extra.get('radius'),end=q.get('end'),**output)


def fit(rows, arm):
    measured = [r for r in rows if r[arm] is not None]
    errors = np.array([r[arm]-r['T'] for r in measured])
    true = np.abs(errors) < .50
    return dict(n=len(rows), measured=len(measured),
                clips=len({r['key'] for r in measured}), hits=int(true.sum()),
                hits_clips=len({r['key'] for r,b in zip(measured,true) if b}),
                coverage=len(measured)/len(rows) if rows else None,
                accuracy=float(true.mean()) if measured else None,
                mae=float(np.abs(errors).mean()) if measured else None,
                bias=float(errors.mean()) if measured else None,
                over1=int((np.abs(errors)>=1.).sum()),
                max_error=float(np.abs(errors).max()) if measured else None)


def table(rows, arms=ARMS):
    return {key:fit(rows,key) for key in arms}


def alarms(rows):
    def count(aa):
        return dict(cuts=len(aa),clips=len({r['key'] for r in aa}),families=len({r['group'] for r in aa}))
    info = {'tested':count(rows)}
    for key in ARMS:
        matches = [r for r in rows if r[key] is not None]
        info[key] = count(matches)
        info[key]['new'] = count([r for r in matches if r['36'] is None])
    return info


def compare(rows):
    # La cobertura, los aciertos y el error comparten en cada réplica las mismas manos.
    ids = {s:i for i,s in enumerate(sorted({r['group'] for r in rows}))}
    rng = np.random.default_rng(371031)
    data = np.zeros((len(ids),7))
    for r in rows:
        g = ids[r['group']]
        data[g,0] += 1.
        for j,key in enumerate(('36','37')):
            if r[key] is not None:
                e = abs(r[key]-r['T'])
                data[g,1+3*j:4+3*j] += [1., float(e<.5), e]
    ix = rng.integers(0,len(ids),size=(5000,len(ids)))
    all_rows = np.concatenate((data.sum(0,keepdims=True),data[ix].sum(1)))
    n,a,h,e,b,k,f = all_rows.T
    def limits(v):
        x = v[1:][np.isfinite(v[1:])]
        if not len(x) or not np.isfinite(v[0]):
            return None
        return dict(delta=float(v[0]),ci95=np.quantile(x,[.025,.975]).tolist(),valid=len(x))
    with np.errstate(divide='ignore',invalid='ignore'):
        return dict(families=len(ids),coverage_pp=limits(100*(b-a)/n),
                    hits_pp=limits(100*(k-h)/n),accuracy_pp=limits(100*(k/b-h/a)),mae=limits(f/b-e/a))


def primary(rows, mode):
    window = WINDOWS[mode]
    planned = [r for r in rows if r['label'] in window and r['T'] >= 6.]
    part = [r for r in planned if r['flag']=='observable']
    added = [r for r in part if r['36'] is None and r['37'] is not None]
    stats = dict(planned=len(planned),absent=len(planned)-len(part),pooled=table(part),
                 windows={k:table([r for r in part if r['label']==k]) for k in window},
                 new=fit(added,'37'),delta=compare(part),
                 rejects36=dict(Counter(r['status36'] for r in part if r['36'] is None)),
                 rejects37=dict(Counter(r['reason37'] for r in part if r['37'] is None)),
                 routes=dict(Counter(r['via'] for r in part)),
                 within_band_new=sum(abs(r['37']-r['T'])<=r['radius'] for r in added),
                 median_radius_new=float(np.median([r['radius'] for r in added])) if added else None)
    split = {'6-8':lambda r:r['T']<8., '8-10':lambda r:8.<=r['T']<10., '10+':lambda r:r['T']>=10.,
             'guante':lambda r:r['glove'], 'mano':lambda r:not r['glove'],
             'vecino':lambda r:r['neighbor'], 'tres':lambda r:r['fingers']==3,
             'foco':lambda r:r['intense'], 'mixta':lambda r:r.get('mixed',False)}
    stats['subsets'] = {k:table([r for r in part if test(r)],MAIN) for k,test in split.items()}
    stats['fast'] = table([r for r in rows if r['label'] in window and r['flag']=='observable' and r['T']<6.])
    return stats


def safety(rows):
    unsafe = [r for r in rows if r['flag'] in ('control','antes','incompleto')]
    obj = {k:alarms([r for r in unsafe if r['flag']==k]) for k in ('control','antes','incompleto')}
    obj['all'] = alarms(unsafe)
    obj['incidents'] = [{k:r[k] for k in ('bank','group','key','label','flag','T','duration','36','37','estricto')}
                        for r in unsafe if r['37'] is not None]
    return obj


def contrast(rows):
    slow = [r for r in rows if r['T']>=6.]
    output = {k:primary(rows,k) for k in WINDOWS}
    for label in ('azar','fijo'):
        match = [r for r in slow if r['label']==label]
        output[label] = dict(before=alarms([r for r in match if r['flag']=='antes']),
                             after=table([r for r in match if r['flag']=='observable']))
    return output


def totals(rows):
    return dict(families=len({r['group'] for r in rows}),clips=len({r['key'] for r in rows}),
                n=len(rows),flags=dict(Counter(r['flag'] for r in rows)))


def main():
    rows = [r for b in BANKS for r in evaluate(b)]
    assert len(rows) == 240*2*9+60*2*9+96*(6+9)
    assert len(rows) == len({(r['key'],r['label']) for r in rows})
    output = contrast([r for r in rows if r['bank']=='examen'])
    output['safety'] = safety(rows)
    output['banks'] = {b:dict(totals=totals([r for r in rows if r['bank']==b]),
                              safety=safety([r for r in rows if r['bank']==b])) for b in BANKS}
    output['totals'] = totals(rows)
    count = output['safety']['control']['tested']['families']
    if not output['safety']['control']['37']['families']:
        output['upper95_zero_control_per_family'] = 1.-.05**(1./count)
    save(ROOT/'resultado.json',output)
    with (ROOT/'resultado.csv').open('w',encoding='utf-8-sig',newline='') as f:
        cols = ['bank','group','key','kind','label','T','rest','duration','flag','glove','fingers','neighbor',
                'mixed','intense','end','status36','via','reason37','radius',*ARMS]
        wr = csv.DictWriter(f,fieldnames=cols,extrasaction='ignore')
        wr.writeheader()
        wr.writerows(rows)


if __name__ == '__main__':
    if '--historico' in sys.argv:
        aa = list(evaluate('historico'))
        assert len(aa)==6400
        save(ROOT/'historico.json',dict(t99=primary(aa,'t99'),safety=safety(aa),totals=totals(aa)))
    else:
        main()
