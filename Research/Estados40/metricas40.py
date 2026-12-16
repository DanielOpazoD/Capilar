"""Denominadores por video y por corte. Remuestrear la mano, incluidos sus cortes repetidos."""
from collections import defaultdict
import numpy as np
from evaluar38 import stats

ARMS = ('38c','39C','40')
WINDOWS = {k:tuple(f'{k}_{v:g}' for v in (1.,3.,4.5)) for k in ('t90','t99')}


def table(rows,arms=ARMS):
    return {k:stats(rows,k) for k in arms}


def paired(rows,other):
    groups = {g:i for i,g in enumerate(sorted({r['group'] for r in rows}))}
    units = np.zeros((len(groups),9))
    common = []
    for r in rows:
        x = units[groups[r['group']]]
        x[0] += 1.
        for i,k in enumerate((other,'40')):
            if r[k] is not None:
                x[1+i] += 1.
                x[3+i] += abs(r[k]-r['T'])<.50
                x[5+i] += abs(r[k]-r['T'])
        if r[other] is not None and r['40'] is not None:
            common.append(r)
            x[7] += 1.
            x[8] += abs(r['40']-r['T'])-abs(r[other]-r['T'])
    rng = np.random.default_rng(405011)
    samples = rng.integers(0,len(groups),size=(5000,len(groups)))
    n,b,a,bh,ah,be,ae,c,ce = np.vstack([units.sum(0),units[samples].sum(1)]).T
    def ci(z):
        finite = z[1:][np.isfinite(z[1:])]
        if not len(finite) or not np.isfinite(z[0]):
            return None
        return dict(d=float(z[0]),ci=np.quantile(finite,[.025,.975]).tolist(),draws=len(finite))
    with np.errstate(divide='ignore',invalid='ignore'):
        return dict(hands=len(groups),common=table(common,(other,'40')),
                    coverage_pp=ci((a-b)*100/n),hits_pp=ci((ah-bh)*100/n),
                    accuracy_pp=ci((ah/a-bh/b)*100),
                    conditional_mae=ci(ae/a-be/b),shared_mae=ci(ce/c))


def window(rows,ref):
    targets = [r for r in rows if r['bank']=='examen' and r['T']>10. and r['label'] in WINDOWS[ref]]
    usable = [r for r in targets if r['flag']=='observable']
    assert len(targets)==480
    by_file = defaultdict(list)
    for r in usable:
        by_file[r['key']].append(r)
    # Primer resultado en la ventana. No elegir retrospectivamente el más cercano al T90.
    first = []
    for group in by_file.values():
        seq = sorted(group,key=lambda r:r['stop'])
        first.append(dict(seq[0],**{k:next((r[k] for r in seq if r[k] is not None),None) for k in ARMS}))
    conditions = {'guante':lambda r:bool(r['glove']),'sin_guante':lambda r:not r['glove'],
                  'varios':lambda r:r['fingers']>1,'vecino':lambda r:r['neighbor'],
                  'reflejo':lambda r:r['intense']}
    return dict(planned=len(targets),excluded=len(targets)-len(usable),cuts=table(usable),
                files=table(first),paired={k:paired(usable,k) for k in ARMS[:-1]},
                paired_files={k:paired(first,k) for k in ARMS[:-1]},
                margins={v:table([r for r in usable if r['label']==v]) for v in WINDOWS[ref]},
                times={str(s):table([r for r in usable if s<r['T']<=s+2]) for s in (10,12,14,16)},
                conditions={s:table([r for r in usable if cond(r)]) for s,cond in conditions.items()})


def negatives(rows):
    def count(a):
        result = {}
        for k in ARMS:
            errors = [r for r in a if r[k] is not None]
            result[k] = dict(issued=len(errors),cuts=len(a),files=len({x['key'] for x in a}),
                             bad_files=len({x['key'] for x in errors}),
                             bad_hands=len({x['group'] for x in errors}))
        return result
    return {s:count([r for r in rows if r['flag']==s]) for s in ('control','incompleto','antes')}


def confusion(visits):
    a = np.zeros((4,5),int)
    for v in visits:
        a[v['truth'],v['state']] += 1
    n = int(a.sum())
    covered = int(a[:,:4].sum())
    return dict(n=n,coverage=covered/n if n else None,
                accuracy=float(a.trace()/covered) if covered else None,matrix=a.tolist())
