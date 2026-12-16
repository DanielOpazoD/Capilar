"""Evaluación posterior a la predicción. Se conserva el apareamiento por escena."""
from collections import Counter
from pathlib import Path
from hashlib import sha256
import json
import sys
import numpy as np

OLD, NEW = 'corrected90','trial90'


def load(root, expected):
    def read(name):
        with (root/(name+'.jsonl')).open() as f:
            raw = [json.loads(line) for line in f]
        bykey = {r['key']:r for r in raw}
        if len(raw)!=expected or len(bykey)!=expected:
            raise ValueError(name, 'faltan datos o hay duplicados')
        return bykey
    truth, pred = read('truth'),read('lectura')
    if truth.keys()!=pred.keys():
        raise ValueError('identificadores discordantes')
    for key,r in truth.items():
        p = pred[key]
        if p['hash']!=r['hash'] or p['hash']!=sha256((root/'clips'/(key+'.mp4')).read_bytes()).hexdigest():
            raise ValueError(key,'huella incorrecta')
        r.update(p)
    return list(truth.values())


def error(r, k):
    return abs(r[k]-r['cfg']['t90']) if r.get(k) is not None else np.inf


def summary(rows, k):
    cases = [r for r in rows if not r['cfg']['control']]
    controls = [r for r in rows if r['cfg']['control']]
    scored = [r for r in cases if r.get(k) is not None]
    e = np.array([error(r,k) for r in scored])
    return dict(total=len(cases),read=len(e),hit=int(sum(e<.5)),
                mae=round(float(np.mean(e)),4) if len(e) else None,
                p90=round(float(np.quantile(e,.9)),4) if len(e) else None,
                controls=len(controls),false=sum(r.get(k) is not None for r in controls))


def compare(rows):
    common = [r for r in rows if all(r.get(k) is not None for k in [OLD,NEW])]
    return dict(old=summary(rows,OLD),new=summary(rows,NEW),
                paired=[summary(common,k) for k in (OLD,NEW)])


def shift(rows):
    ref = {r['group']:r for r in rows if r['variant']=='base'}
    out = {}
    for variant in ('pigmento','giro','auto','reflejo','luz','conjunto'):
        pairs = [(ref[r['group']],r) for r in rows if r['variant']==variant]
        common = [(a,b) for a,b in pairs if all(x.get(k) is not None for x in (a,b) for k in (OLD,NEW))]
        out[variant] = dict(n=len(common),median=[round(float(np.median([abs(a[k]-b[k]) for a,b in common])),4)
                                                 if common else None for k in (OLD,NEW)])
    return out


def interval(rows):
    # Una única unidad de remuestreo por semilla, incluyendo sus siete variantes.
    delta = []
    for group in sorted({r['group'] for r in rows}):
        z = [r for r in rows if r['group']==group and not r['cfg']['control']]
        delta.append((summary(z,NEW)['hit']-summary(z,OLD)['hit'])/len(z))
    dif = np.random.default_rng(231221).choice(delta,(10000,len(delta))).mean(axis=1)
    return np.round(np.quantile(100*dif,[.025,.975]),2).tolist()


def geometry(rows):
    found = [r for r in rows if 'x' in r]
    def near(r):
        return np.linalg.norm(r['xy']-np.array([r['x'],r['y']]))<=r['r']
    return dict(n=len(rows),found=len(found),near=sum(int(near(r)) for r in found),
                onsetMAE=round(float(np.mean([abs(3-r['onset']) for r in found])),4),
                nearHit=[sum(int(near(r) and error(r,k)<.5 and not r['cfg']['control']) for r in found)
                         for k in (OLD,NEW)])


def factorial(rows):
    out = {}
    for flash in [False,True]:
        for auto in [False,True]:
            cond = [r for r in rows if r['cfg']['auto']==auto and r['cfg']['flash']==flash]
            counts = Counter(r['group'] for r in cond if r.get('fit') and r.get('ratioFit'))
            for codec in ('rgb','420'):
                part = [r for r in cond if r['variant']==codec]
                matched = [r for r in part if counts[r['group']]==2]
                out[f'{int(flash)}{int(auto)}-{codec}'] = dict(all=summary(part,NEW),
                         green=summary(matched,'fit'),ratio=summary(matched,'ratioFit'))
    return out


def evaluate(folder):
    rows = load(folder/'prueba',960)
    fact = load(folder/'factorial',256)
    if {r['cfg']['seed'] for r in rows}&{r['cfg']['seed'] for r in fact}:
        raise ValueError('Semillas repetidas')
    return dict(overall=compare(rows),raw=summary(rows,'raw90'),
                bootstrapPP=interval(rows),tracking=geometry(rows),shift=shift(rows),
                reasons=Counter(r['reason'] for r in rows if not r['cfg']['control']),
                variant={v:compare([r for r in rows if r['variant']==v]) for v in sorted({r['variant'] for r in rows})},
                duration={str(t):compare([r for r in rows if r['cfg']['t90']==t and not r['cfg']['control']])
                          for t in sorted({r['cfg']['t90'] for r in rows})},
                strata={k+str(v):compare([r for r in rows if r['cfg'][k]==v])
                        for k in ('shape','glove','neighbor','fps') for v in sorted({r['cfg'][k] for r in rows})},
                factorial=factorial(fact),factorTotal=compare(fact))


if __name__=='__main__':
    result = evaluate(Path(sys.argv[1]))
    Path(sys.argv[2]).write_text(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
    print(result['overall'],result['bootstrapPP'],result['tracking'],result['reasons'])
    for k,d in result['variant'].items():
        print(k,[(r['read'],r['hit'],r['mae'],r['false']) for r in (d['old'],d['new'])])
