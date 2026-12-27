"""Puntuación de las predicciones congeladas, con apareamiento por escena."""
from collections import Counter,defaultdict
from pathlib import Path
from hashlib import sha256
import json
import sys
import numpy as np


def load(w,split):
    size = {'piloto':144,'calibrar':60,'prueba':720,'replica':576}[split]
    def table(name):
        rows = [json.loads(s) for s in (w/split/(name+'.jsonl')).read_text().splitlines()]
        d = {r['key']:r for r in rows}
        if len(d)!=size or len(rows)!=size:
            raise ValueError('Faltan predicciones o hay duplicados')
        return d
    truth,preds = table('truth'),table('pred')
    if truth.keys()!=preds.keys():
        raise ValueError('Archivos discordantes')
    for k,r in truth.items():
        p = preds[k]
        if p['hash']!=r['hash'] or sha256((w/split/'clips'/(k+'.mp4')).read_bytes()).hexdigest()!=r['hash']:
            raise ValueError('Huella incorrecta')
        r['p'] = p
    return list(truth.values())


def mean(a):
    return round(float(np.mean(a)),5) if len(a) else None


def quantile(a,q=.5):
    return round(float(np.quantile(a,q)),5) if len(a) else None


def error(r,k):
    return abs(r['p'][k]-r['cfg']['t90']) if r['p'].get(k)!=None else np.inf


def stats(rows,k,radius=None):
    cases = [r for r in rows if not r['control']]
    control = [r for r in rows if r['control']]
    e = [error(r,k) for r in cases if r['p'].get(k)!=None]
    out = dict(n=len(cases),read=len(e),hit=sum(d<.5 for d in e),mae=mean(e),p90=quantile(e,.9),
               controls=len(control),fp=sum(r['p'].get(k)!=None for r in control))
    if radius is not None:
        out['covered'] = sum(d<=radius for d in e)
    return out


def pair(rows,radius):
    return dict(old=stats(rows,'old'),new=stats(rows,'value',radius))


def radius(rows):
    errors = sorted(error(r,'value') for r in rows if r['p'].get('value')!=None)
    k = int(np.ceil((len(errors)+1)*.90))
    if k>len(errors):
        raise ValueError('Calibración insuficiente')
    return errors[k-1]


def drift(groups,common):
    out = {}
    for k in ('old','value'):
        needed = ('old','value') if common else [k]
        changes = [g['lento']['p'][k]-g['rapido']['p'][k] for g in groups
                   if all(g[label]['p'].get(key)!=None for key in needed for label in ['lento','rapido'])]
        out[k] = dict(n=len(changes),median=quantile(np.abs(changes)),signedMean=mean(changes),
                      within=sum(abs(d)<=.2 for d in changes))
    return out


def tracking(rows):
    before,after,onset = [],[],[]
    for r in rows:
        p = r['p']
        if 'curves' not in p:
            continue
        onset.append(abs(r['onset']-p['onset']))
        if not r['moving']:
            continue
        c = p['curves']
        time = np.asarray(c['t'])+p['onset']-r['onset']
        ids = np.rint(time*r['cfg']['fps']).astype(int)
        truth = np.asarray(r['truthXY'])
        use = (time>.3)&(time<7)&(ids<len(truth))
        if not np.any(use):
            continue
        # Desplazamiento relativo al final. No confundir error del centro y deriva.
        actual = truth[ids[use]]-truth[-1]
        for name,errors in [('tracked',before),('xy',after)]:
            est = np.asarray(c[name])
            d = est[use]-np.median(est[-12:],axis=0)-actual
            errors.append(float(np.linalg.norm(d,axis=1).mean()))
    return dict(tracks=len(after),onsetMAE=mean(onset),registrationPx=mean(before),jointPx=mean(after))


def evaluate(rows,rad,ablate=False):
    indexed = defaultdict(dict)
    for r in rows:
        indexed[r['group']][r['variant']] = r
    groups = list(indexed.values())
    if any(len(g)!=12 for g in groups):
        raise ValueError('Grupo incompleto')
    shared = [r for r in rows if r['p'].get('old') and r['p'].get('value') and not r['control']]
    diff = []
    for g in groups:
        old,new = pair(list(g.values()),rad).values()
        diff.append([(new['hit']-old['hit'])/8,(new['fp']-old['fp'])/4])
    boot = np.random.default_rng(250804).integers(0,len(groups),(10000,len(groups)))
    ci = np.quantile(np.asarray(diff)[boot].mean(axis=1)*100,[.025,.975],axis=0)
    result = dict(overall=pair(rows,rad),common=pair(shared,rad),intervalPP=ci.round(3).tolist(),
                  driftCommon=drift(groups,True),driftAvailable=drift(groups,False),tracking=tracking(rows),
                  reasons=dict(Counter(r['p']['reason'] for r in rows if not r['control'])),
                  conditions={k:pair([g[k] for g in groups],rad) for k in groups[0]},
                  profiles={c:pair([r for r in rows if r['camera']==c],rad)
                            for c in sorted({r['camera'] for r in rows})})
    if ablate:
        result['ablation'] = {k:stats(rows,k) for k in ('ungated','noShine','noMotion','noTime','rawOnly','value')}
        result['heldOut'] = {k:mean([r['p']['withheld'][k] for r in rows if 'withheld' in r['p']])
                             for k in ('joint','noShine','noMotion','noTime')}
    return result


if __name__=='__main__':
    w = Path(sys.argv[1])
    seen = set()
    for split in ['aprender','piloto','calibrar','prueba','replica']:
        seeds = {r['cfg']['seed'] for r in map(json.loads,(w/split/'truth.jsonl').read_text().splitlines())}
        if seeds & seen:
            raise ValueError('Semillas solapadas')
        seen |= seeds
    cal = load(w,'calibrar')
    rad = radius(cal)
    d = dict(radius=rad,calibration=stats(cal,'value'))
    for split in ['piloto','prueba','replica']:
        d[split] = evaluate(load(w,split),rad,split!='replica')
        print(split,d[split]['overall'],d[split]['driftCommon'])
    Path(sys.argv[2]).write_text(json.dumps(d,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
