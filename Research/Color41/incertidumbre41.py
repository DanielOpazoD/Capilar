"""Bandas empíricas separadas para la señal óptica y para cada primer cierre."""
from collections import defaultdict
import math
import json
import numpy as np
from referencia41 import marks,ROOT
from registros41 import bank


def order_stat(scores,level=.90):
    # Un máximo por mano. Usar el siguiente orden estadístico por encima del nivel.
    k = int(math.ceil((len(scores)+1)*level))
    if k>len(scores):
        raise ValueError('Muy pocas manos evaluables para calibrar la banda')
    return float(sorted(scores)[k-1])


def optical_rows(name,records,trial=False):
    for s,seq,*_ in records:
        if s['kind']=='control' or s.get('slot') or s.get('pause'):
            continue
        path = ROOT/'verdad'/name/(s['key']+'.json')
        if not path.exists() and trial:
            continue
        truth = json.loads(path.read_text())
        traces = {x['m']['tick']:x for x in seq}
        for label,tick in marks(s).items():
            item = dict(key=s['key'],family=s['seed'],kind=s['kind'],T=s['T'],alternate=s.get('alternate',False),
                        label=label,tick=tick,glove=s['glove'],multiple=s['n']>1,intense=s['intense'])
            target = truth.get(str(tick))
            if not target:
                yield item
                continue
            c = traces[tick]['color']
            if abs(c['observed']-target['recent'])>1.e-6:
                raise ValueError('El color no corresponde a la trayectoria')
            yield dict(item,**target,spatial=c['spatial'],limit=c['limit'],scale=c['optical_sd'],
                       signal=c['observed'],debt=c['debt'],tt=c['t'],width=c['rel_sd'])


def quantile_by_hand(entries):
    reduced = defaultdict(float)
    for family,score in entries:
        reduced[family] = max(reduced[family],score)
    return dict(factor=order_stat(reduced.values()),hands=len(reduced))


def calibrate_color(rows):
    return quantile_by_hand((r['family'],abs(r['truth']-r['limit'])/r['scale']) for r in rows
                             if 'truth' in r and r['T'] and float(r['label'])>0.)


def photo_metrics(rows,factor):
    valid = [r for r in rows if 'truth' in r]
    seen = defaultdict(list)
    for r in valid:
        seen[r['family']].append(abs(r['truth']-r['limit'])<=r['scale']*factor)
    out = dict(planned=len(rows),usable=len(valid),hands=len(seen),all_covered=sum(all(v) for v in seen.values()))
    if not valid:
        return out
    widths = np.array([r['scale']*factor for r in valid])
    out.update(within=int(sum(sum(v) for v in seen.values())),median_radius=float(np.median(widths)))
    for k in ('tail','recent','free','spatial','limit'):
        v = np.array([r[k]-r['truth'] for r in valid])
        out[k] = dict(mae=float(abs(v).mean()),median=float(np.median(abs(v))),
                      bias=float(v.mean()),p90=float(np.quantile(abs(v),.90)))
    for k in ('recent','free'):
        group = {key:i for i,key in enumerate(seen)}
        a = np.zeros((len(group),2))
        for r in valid:
            a[group[r['family']]] += (abs(r['limit']-r['truth'])-abs(r[k]-r['truth']),1.)
        rng = np.random.default_rng(411105)
        err,n = a[rng.integers(0,len(a),size=(5000,len(a)))].sum(1).T
        out['delta_'+k] = np.quantile(err/n,[.025,.975]).tolist()
    return out


def by_window(rows,factor):
    groups = {lbl:[r for r in rows if r['label']==lbl] for lbl in ('-0.5','1.0','3.0','4.5','15.0','25.0')}
    total = [r for r in rows if r['T'] and float(r['label'])>0]
    groups.update(all=total,usual=[r for r in total if r['kind']=='positivo' and not r['alternate']],
                  alternative=[r for r in total if r['alternate']],slow=[r for r in total if r['kind']=='lento'],
                  glare=[r for r in total if r['intense']],incomplete=[r for r in rows if not r['T']])
    return {name:photo_metrics(group,factor) for name,group in groups.items()}
