"""Solo después de la inferencia. Contrastar a nivel de semilla y de archivo."""
from pathlib import Path
from collections import Counter,defaultdict
from hashlib import sha256
import json
import sys
import numpy as np
from pose24 import normal


def join(folder,results,n):
    def rows(path):
        raw = [json.loads(line) for line in path.read_text().splitlines()]
        d = {r['key']:r for r in raw}
        if len(raw)!=n or len(d)!=n:
            raise ValueError('Faltan datos o se duplicaron identificadores')
        return d
    truth,pred = rows(folder/'truth.jsonl'),rows(results)
    if truth.keys()!=pred.keys():
        raise ValueError('Identificadores diferentes')
    for key,r in truth.items():
        if r['hash']!=pred[key]['hash'] or r['hash']!=sha256((folder/'clips'/(key+'.mp4')).read_bytes()).hexdigest():
            raise ValueError('Huella incorrecta')
        r['p'] = pred[key]
    return list(truth.values())


def hit(r,k):
    t = r['p'].get(k)
    return int(t is not None and abs(t-r['cfg']['t90'])<.5)


def avg(x):
    return round(float(np.mean(x)),4) if len(x) else None


def q(x,p=.5):
    return round(float(np.quantile(x,p)),4) if len(x) else None


def stats(rows,k):
    cases = [r for r in rows if not r['cfg']['control']]
    neg = [r for r in rows if r['cfg']['control']]
    err = [abs(r['cfg']['t90']-r['p'][k]) for r in cases if r['p'].get(k)!=None]
    return dict(total=len(cases),read=len(err),correct=sum(hit(r,k) for r in cases),
                mae=avg(err),p90=q(err,.9),controls=len(neg),
                false=sum(r['p'].get(k)!=None for r in neg))


def pair(rows):
    return {k:stats(rows,k) for k in ('previous','value')}


def pose_score(rows):
    valid = [r for r in rows if 'angles' in r['p']]
    est = np.array([r['p']['angles'] for r in valid])
    truth = np.array([[r['cfg'].get(k,0) for k in ('yaw','pitch','roll')] for r in valid])
    radii = np.array([r['p']['radius'] for r in valid])
    err = abs(est-truth)
    angular = [np.degrees(np.arccos(np.clip(normal(a)@normal(b),-1,1))) for a,b in zip(est,truth)]
    def distance(r,origin):
        p = r['p']
        return np.linalg.norm(np.array(p[origin][:2])-r['center'])/p['tip'][2]
    return dict(n=len(valid),mae=err.mean(axis=0).round(3).tolist(),
                zero=np.abs(truth).mean(axis=0).round(3).tolist(),
                radii=radii[0].round(3).tolist(),coverage=(err<=radii).mean(axis=0).round(4).tolist(),
                normalMAE=avg(angular),normalP90=q(angular,.9),
                centerError=[avg([distance(r,k) for r in valid]) for k in ('tip','center')],
                onTarget=sum(int(distance(r,'center')<=1) for r in valid),
                accurateOnTarget=sum(int(distance(r,'center')<=1 and not r['cfg']['control'] and hit(r,'value')) for r in valid))


def interventions(groups):
    out = {}
    for first,second in [('rapido','lento'),('limpia','igual'),('igual','auto'),
                          ('igual','calida'),('igual','desconocida')]:
        matched = [(g[first],g[second]) for g in groups if all(g[c]['p'].get(k) is not None
                   for c in (first,second) for k in ('previous','value'))]
        result = dict(n=len(matched))
        for k in ('previous','value'):
            delta = [b['p'][k]-a['p'][k] for a,b in matched]
            result[k] = dict(absoluteMedian=q(np.abs(delta)),signed=avg(delta),mae=avg(np.abs(delta)))
        out[first+'-'+second] = result
    return out


def summarize(rows):
    groups = defaultdict(dict)
    for r in rows:
        groups[r['group']][r['condition']] = r
    groups = list(groups.values())
    if len(groups)!=72 or any(len(g)!=12 for g in groups):
        raise ValueError('Banco incompleto')
    common = [r for r in rows if r['p'].get('previous') and r['p'].get('value') and not r['cfg']['control']]
    delta = []
    for g in groups:
        a,b = pair(list(g.values())).values()
        delta.append([(b['correct']-a['correct'])/7,(b['false']-a['false'])/5])
    indices = np.random.default_rng(240014).integers(0,len(groups),(10000,len(groups)))
    ci = np.quantile(np.array(delta)[indices].mean(axis=1)*100,[.025,.975],axis=0)
    def by(fn):
        return {str(v):pair([r for r in rows if fn(r)==v]) for v in sorted({fn(r) for r in rows})}
    return dict(overall=pair(rows),common=pair(common),ciPP=ci.round(2).tolist(),
                pose=pose_score(rows),sensitivity=interventions(groups),
                ablations={k:stats(rows,k) for k in ('unfiltered','fixed','adapted','flat','value')},
                compensated=sum(bool(r['p'].get('adaptive')) and bool(r['p'].get('value')) for r in rows),
                conditions=by(lambda r:r['condition']),duration=by(lambda r:r['cfg']['t90']),
                glove=by(lambda r:r['cfg']['glove']),neighbor=by(lambda r:r['cfg']['neighbor']),
                reasons=Counter(r['p']['reason'] for r in rows if not r['cfg']['control']))


if __name__=='__main__':
    w,old,dest = map(Path,sys.argv[1:])
    new = join(w/'prueba',w/'prueba.jsonl',864)
    prior = join(old/'prueba',w/'anterior.jsonl',960)
    seen = set()
    for split in ('piloto','calibracion','pares','prueba'):
        seeds = {r['cfg']['seed'] for r in map(json.loads,(w/split/'truth.jsonl').read_text().splitlines())}
        if seeds & seen:
            raise ValueError('Semillas solapadas')
        seen |= seeds
    results = summarize(new)
    results['historical'] = pair(prior)
    results['oldFive'] = [dict(group=r['group'],variant=r['variant'],new=r['p'].get('value'),
                               reason=r['p']['reason']) for r in prior if r['cfg']['control'] and r['p'].get('previous')]
    dest.write_text(json.dumps(results,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
    print(results['overall'],results['historical'])
