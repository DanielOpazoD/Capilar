"""Métricas emparejadas, inferencia y contrato de datos de la ronda 26."""
from pathlib import Path
from collections import defaultdict
from hashlib import sha256
import json
import numpy as np

COUNTS = {'aprender':(288,1440),'piloto':(24,240),'calibrar':(96,96),
          'prueba':(72,720),'externo':(48,480),'contraste':(144,576),'umbral':(120,360)}


def read(path,n):
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    d = {r['key']:r for r in rows}
    if len(rows)!=n or len(d)!=n:
        raise ValueError(f'Filas incompletas o duplicadas en {path}')
    return d


def join(root,split,method='pred',verify=True):
    folder = root/split
    n = COUNTS[split][1]
    labels = read(folder/'truth.jsonl',n)
    pred = read(folder/(method+'.jsonl'),n)
    if labels.keys()!=pred.keys():
        raise ValueError('Identificadores distintos')
    for key,r in labels.items():
        p = pred[key]
        if r['hash']!=p['hash'] or (verify and r['hash']!=sha256((folder/'clips'/(key+'.mp4')).read_bytes()).hexdigest()):
            raise ValueError('Video alterado')
        r['p'] = p
    return list(labels.values())


def error(r,k):
    pred = r['p'].get(k)
    return abs(pred-r['cfg']['t90']) if pred is not None else np.inf


def q(x,p=.5):
    return round(float(np.quantile(x,p)),5) if len(x) else None


def avg(x):
    return round(float(np.mean(x)),5) if len(x) else None


def performance(rows,k):
    cases = [r for r in rows if not r['control']]
    controls = [r for r in rows if r['control']]
    e = [error(r,k) for r in cases if r['p'].get(k) is not None]
    return dict(n=len(cases),read=len(e),hits=sum(d<.5 for d in e),mae=avg(e),p90=q(e,.9),
                controls=len(controls),fp=sum(r['p'].get(k) is not None for r in controls))


def group_by_scene(rows):
    groups = defaultdict(dict)
    for row in rows:
        g = groups[row['group']]
        if row['variant'] in g:
            raise ValueError('Versión repetida en escena')
        g[row['variant']] = row
    return list(groups.values())


def contrasts(groups,key,required):
    # Una pareja por escena. Cada eje mantiene el otro factor fijo.
    out = {}
    for a,b in [('rapido','lento'),('otroRapido','otroLento'),
                ('rapido','otroRapido'),('lento','otroLento')]:
        pairs = [(g[a],g[b]) for g in groups
                 if all(g[tag]['p'].get(k) is not None for tag in (a,b) for k in required)]
        actual = np.asarray([v['cfg']['t90']-u['cfg']['t90'] for u,v in pairs])
        estimated = np.asarray([v['p'][key]-u['p'][key] for u,v in pairs])
        diff = np.abs(estimated-actual)
        out[a+'-'+b] = dict(n=len(pairs),medianAbs=q(diff),meanAbs=avg(diff),within=int(sum(diff<=.20)),
                             correctOrder=int(sum(actual*estimated>0)) if np.any(actual) else None,
                             signed=avg(estimated-actual))
    return out


def split_check(root):
    seen = set()
    for split,(groups,n) in COUNTS.items():
        rows = read(root/split/'truth.jsonl',n).values()
        seeds = {r['cfg']['seed'] for r in rows}
        if seeds&seen or len(seeds)!=groups:
            raise ValueError('Semillas repetidas')
        seen |= seeds


def bootstrap(groups,old,new):
    # Agrupar las diferencias antes del remuestreo, incluidos los controles.
    scores = []
    for g in groups:
        a,b = [performance(g.values(),k) for k in (old,new)]
        scores.append([(b['hits']-a['hits'])/a['n'],(b['fp']-a['fp'])/a['controls']])
    idx = np.random.default_rng(260012).integers(0,len(scores),(10000,len(scores)))
    return np.quantile(np.array(scores)[idx].mean(axis=1)*100,[.025,.975],axis=0).round(3).tolist()
