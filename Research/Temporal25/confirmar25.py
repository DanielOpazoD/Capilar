"""Informe prospectivo del segundo lector, sobre escenas inéditas."""
import sys
import json
from pathlib import Path
from hashlib import sha256
import numpy as np
from evaluar25 import mean,quantile,evaluate,pair,radius,stats


def read(root,split):
    folder = root/split
    labels = [json.loads(l) for l in (folder/'truth.jsonl').read_text().splitlines()]
    pred = [json.loads(l) for l in (folder/'segundo.jsonl').read_text().splitlines()]
    predicted = {p['key']:p for p in pred}
    if len(labels)!=len(pred) or len(pred)!=len(predicted) or len(labels)!=len(set(r['key'] for r in labels)):
        raise ValueError('Longitud o duplicación')
    for r in labels:
        p = predicted[r['key']]
        if p['hash']!=r['hash'] or p['hash']!=sha256((folder/'clips'/(r['key']+'.mp4')).read_bytes()).hexdigest():
            raise ValueError('Integridad')
        if p.get('curves') is None:
            p.pop('curves',None)
        if p.get('value') is not None and p['old'] is None:
            raise ValueError('Se incumple la restricción de elegibilidad')
        r['p'] = p
    return labels


def score(root):
    seen = set()
    for split,n in [('aprender',96),('serie',192),('piloto',12),('calibrar',60),
                    ('prueba',60),('replica',48),('confirmar',72)]:
        seeds = {r['cfg']['seed'] for r in map(json.loads,(root/split/'truth.jsonl').read_text().splitlines())}
        if seeds & seen or len(seeds)!=n:
            raise ValueError('Semillas')
        seen |= seeds
    cal = read(root,'calibrar')
    rad = radius(cal)
    rows = read(root,'confirmar')
    if len(rows)!=864 or len(cal)!=60:
        raise ValueError('Tamaño incorrecto')
    result = evaluate(rows,rad)
    result['radius'] = rad
    result['calibration'] = stats(cal,'value')
    result['pilot'] = pair(read(root,'piloto'),rad)
    result['versions'] = {k:stats(rows,k) for k in ('first','direct','relative','anchor')}
    eligible = [r for r in rows if not r['control'] and r['p'].get('value')]
    median = float(np.median([r['cfg']['t90'] for r in map(json.loads,(root/'serie/truth.jsonl').read_text().splitlines())]))
    result['constant'] = dict(median=median,mae=mean([abs(median-r['cfg']['t90']) for r in eligible]),
                              hit=sum(abs(median-r['cfg']['t90'])<.5 for r in eligible))
    scales = [r['p']['stretch']/r['p']['value'] for r in eligible if r['p'].get('stretch')]
    result['checks'] = dict(n=len(scales),ratio=quantile(scales),medianAbsDeviation=quantile(abs(np.asarray(scales)-1.25)),
                            flat=sum(r['p'].get('flat') is not None for r in eligible))
    bins = [(0,2),(2,3),(3,4),(4,5),(5,6),(6,8)]
    result['ranges'] = {f'{a}-{b}':pair([r for r in rows if a<=r['cfg']['t90']<b and not r['control']],rad)
                        for a,b in bins}
    return result


if __name__=='__main__':
    data = score(Path(sys.argv[1]))
    Path(sys.argv[2]).write_text(json.dumps(data,indent=2,allow_nan=False,ensure_ascii=False)+'\n')
    for k in ('overall','common','driftCommon','intervalPP','checks','radius','versions'):
        print(k,data[k])
    for k,v in data['conditions'].items():
        print(k,[(d['read'],d['hit'],d['mae'],d['fp']) for d in v.values()])
