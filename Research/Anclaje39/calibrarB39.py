"""Regresión robusta de sesgo temporal en presencia de saturación. Solo curvas de formación."""
import json
from functools import lru_cache
import numpy as np
from observar39 import examples,ROOT,save


def baseline(q):
    return .45*q['compact']+.30*q['phase_history']+.25*q['fraction']


def features(q):
    center = baseline(q)
    end = q['end']
    lag = end-center
    h = q['phase_history']
    return [center,lag,lag/center,max(0.,center-12.),q['time']-center,q['history']-center,
            q['phase']-h,q['fraction']-h,q['compact']-h,q['frac_sd'],q['frac_future'],
            q['phase_std'],q['phase_last'],q['phase_conf'],q['debt'],q['plateau'],
            q['shape1'],q['shape3'],q['shape6'],q['shape8'],q['decay'],q['change'],
            q['exc'],q['gap_spatial'],q['glareBody'],q['jitter'],q['tissueBody']]


def train():
    values = []
    for bank in ('curso','formar'):
        for r,views in examples(bank):
            if not r['T']:
                continue
            for node in views:
                v = node.get('obs')
                if (not v or v['phase_conf']<.25 or v['phase_last']>-2.3 or v['frac_future']>.25
                        or v['signal']<2 or v['witness']<1.5 or v['exc']<.04):
                    continue
                center = baseline(v)
                if not 7.<center or not .25<v['end']-center<11.:
                    continue
                values.append((features(v),r['T']-center,.5 if bank=='curso' else 1.,r['seed']))
    x,y,weights,hands = zip(*values)
    y = np.clip(y,-3.,3.)
    x = np.array(x)
    m,s = x.mean(0),x.std(0).clip(.0001)
    u = np.column_stack([np.ones(len(x)),np.clip((x-m)/s,-3.,3.)])
    b = np.zeros(u.shape[1])
    for _ in range(20):
        w = weights/np.maximum(1.,abs(u@b-y)/.8)
        ridge = np.diag([0.]+[.12*sum(weights)]*x.shape[1])
        b = np.linalg.solve((u.T*w)@u+ridge,(u.T*w)@y)
    return dict(mean=m.tolist(),scale=s.tolist(),coef=b.tolist(),hands=len(set(hands)),n=len(x))


@lru_cache(1)
def load():
    return json.loads((ROOT/'sesgo.json').read_text())


def adjusted(q):
    p = load()
    x = (np.asarray(features(q))-p['mean'])/p['scale']
    b = np.asarray(p['coef'])
    return baseline(q)+float(np.clip(b[0]+b[1:]@np.clip(x,-3.,3.),-1.6,2.))


if __name__=='__main__':
    if (ROOT/'codigoB39.sha256').exists():
        raise FileExistsError('Modelo fijado')
    model = train()
    save(ROOT/'sesgo.json',model)
    print(model['hands'],model['n'])
