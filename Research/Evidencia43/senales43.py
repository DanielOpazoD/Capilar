"""Evaluación de la representación, separada de la emisión de una cifra."""
from itertools import groupby
import numpy as np
from banco43 import ROOT,curve,save
from diferencias43 import load


def band(values):
    a = np.asarray(values,dtype=float)
    rng = np.random.default_rng(43591)
    draws = rng.integers(len(a),size=(5000,len(a)))
    return [float(a.mean()),*np.quantile(a[draws].mean(1),[.025,.975]).tolist()]


def visits(seq):
    return {x['m']['tick']:x for x in seq if 'net' in x and x.get('signal') and x['m']['tick']%2}


def level(x):
    return [x['color']['debt'],x['signal']['d']]


def twin(continuous,held):
    a,u = continuous
    b,v = held
    f,g = visits(u),visits(v)
    zero = a['start']+a['T']
    ticks = sorted(t for t in f.keys()&g.keys() if zero<=t<=zero+4.5)
    if not ticks:
        return
    t = ticks[-1]
    return dict(seed=a['seed'],at=t,normal=level(f[t]),partial=level(g[t]),target=b['level'],
                normal_truth=float(curve(t-a['start'],a)),extra=t-zero)


def changes(r,seq):
    # Una sola vista, misma anatomía. Cinco muestras por ventana y sin ventanas
    # que toquen la fase previa a la pausa o al reinicio.
    resume = r['stop']+(r['delay'] if r['group']=='retoma' else 0.)
    for x in reversed(seq):
        if len(x.get('inc',()))<10 or 'net' not in x or x['light']['exc']<=.04:
            continue
        z = x['inc'].astype(float)
        t = z[:,0]+x['m']['onset']-r['start']
        valid = (t>=resume+.4)&(t<=t[-1]-1.)
        if valid.sum()<10:
            continue
        u = t[-1]-t[valid]
        model = z[valid,1]
        simple = z[valid,3]/x['light']['exc']
        actual = curve(t[valid],r)-curve(t[-1],r)
        y = dict(seed=r['seed'],group=r['group'],length=float(u[0]),truth=float(actual[0]))
        for k,val in [('model',model),('simple',simple)]:
            y[k] = dict(slope=float((val@u)/(u@u)),first=float(val[0]),
                        mae=float(abs(val-actual).mean()))
        return y


def audit():
    twins,stay,resume,drift = [],[],[],[]
    for _,rows in groupby(load('examen43'),lambda v:v[0]['seed']):
        by = {r['group']:(r,s) for r,s in rows}
        p = twin(by['normal'],by['parcial'])
        if p:
            twins.append(p)
        for key,out in [('parcial',stay),('retoma',resume)]:
            if key in by:
                v = changes(*by[key])
                if v:
                    out.append(v)
        r,s = by['parcial']
        views = visits(s)
        ticks = sorted(k for k in views if k>=r['start']+r['stop']+1.2)
        if len(ticks)>=2 and ticks[-1]-ticks[0]>=6.:
            debt = np.array([level(views[k]) for k in ticks])
            rate = np.polyfit(np.array(ticks)-ticks[0],debt,1)[0]
            drift.append(rate)
    save(ROOT/'contrastes.json',dict(twins=twins,pause=stay,resume=resume))
    result = dict(twins=len(twins),stalled=len(stay),resumed=len(resume),tracked=len(drift))
    for j,label in enumerate(['41C','43']):
        a,b = [np.array([r[k][j] for r in twins]) for k in ('normal','partial')]
        result[label] = dict(ordered=int((b>a).sum()),both=int(((a<=.10)&(b>.10)).sum()),
                             mistaken=int((b<=.10).sum()),trend=band(np.array(drift)[:,j]),
                             gap=band(b-a))
    for label in ('model','simple'):
        result[label] = dict(slope=band([s[label]['slope'] for s in stay]),
             pause_mae=band([s[label]['mae'] for s in stay]),
             resume_mae=band([s[label]['mae'] for s in resume]),
             proportion=sum(s[label]['first'] for s in resume)/sum(s['truth'] for s in resume))
    print(result)
    save(ROOT/'senales.json',result)


if __name__=='__main__':
    audit()
