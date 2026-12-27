"""Selección histórica y calibración por mano, sin cargar los nuevos exámenes."""
from collections import defaultdict
from math import isfinite
import sys
import numpy as np
from entradas43 import DEV,TEST,CAL,save,ROOT
from diferencias43 import load,digest
from politica43 import timeline,digests,reference,UNKNOWN,DONE,visit,valid,aligned
from reloj43 import fit,predictors
from incertidumbre41 import quantile_by_hand
from salvaguarda41 import timeline as prior

DEVELOP = DEV+TEST+('piloto',)


def read(names):
    assert set(names)<=set(DEVELOP+CAL)
    return [item for name in names for item in load(name)]


def train_rows(data,base):
    for r,seq in data:
        if not r['T']:
            continue
        batch = []
        prev = None
        for x in seq:
            if 'net' not in x:
                continue
            v = visit(x,prev,base)
            prev = x
            if not (v['observed'] and v['state'] in (UNKNOWN,DONE) and valid(x) and x.get('other')
                    and x['light']['exc']>.035 and x['net']['done']>.52 and x['color']['done']>.50):
                continue
            t,z = predictors(x,base['beta'])
            if .25<t<x['light']['end']-.25 and v['at']>=r['start']+r['T']-1.e-7:
                batch.append((r['seed'],z,r['T']-t))
        for row in batch:
            yield row+(1./len(batch),)


def stats(rows):
    errors = np.array([v[1] for v in rows if v[1] is not None])
    return dict(accepted=len(errors),fp=len(rows)-len(errors),mae=float(errors.mean()),
                hits=int((errors<.5).sum()),large=int((errors>=1.).sum()))


def events(data,cfg,old=False):
    for r,seq in data:
        v = list(prior(seq,cfg['prior']) if old else timeline(seq,cfg))[-1]
        e = v['event']
        if e:
            err = None
            if r['T'] and e['at']>=r['start']+r['T']-1.e-7:
                err = abs(e['t90']-r['T'])
            yield r['seed'],err,e['spread']


def train():
    dev,cal = read(DEVELOP),read(CAL)
    assert len(dev)==1412 and len(cal)==368
    assert not {r['seed'] for r,_ in dev}&{r['seed'] for r,_ in cal}
    base = reference('41C')
    hand,z,y,w = map(np.asarray,zip(*train_rows(dev,base)))
    init = dict(prior=base,beta=np.zeros(z.shape[1]).tolist(),temporal={'factor':1.},weights=digests(),change=digest())
    summary = dict(clips=len(dev),hands=len(set(hand)),points=len(hand))
    summary['prior'] = stats(list(events(dev,init,True)))
    summary['no_delta'] = stats(list(events(dev,init)))
    for penalty in (28.,120.):
        folds = []
        for i in range(5):
            ix = hand%5!=i
            cfg = dict(init,beta=fit(z[ix],y[ix],w[ix],penalty).tolist())
            folds.extend(events([(r,s) for r,s in dev if r['seed']%5==i],cfg))
        summary['pen'+str(int(penalty))] = stats(folds)
    summary['calibration_n'] = len(cal)
    cfg = dict(init,beta=fit(z,y,w,120.).tolist())
    scores = list(events(cal,cfg))
    summary['calibration'] = stats(scores)
    cfg['temporal'] = quantile_by_hand((s,err/sd) for s,err,sd in scores if err is not None)
    print(summary,cfg['temporal'])
    if '--sellar' in sys.argv:
        if (ROOT/'regla.json').exists():
            raise FileExistsError('Ya se fijó la regla.')
        save(ROOT/'seleccion.json',summary)
        save(ROOT/'regla.json',cfg)


if __name__=='__main__':
    train()
