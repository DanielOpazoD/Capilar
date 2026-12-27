"""Selección en desarrollo. La calibración solo altera el ancho de la banda breve."""
import json
import numpy as np
from banco44 import ROOT,save
from piloto44 import develop,initial,old,timeline as previous
from politica44 import reference,hashes,timeline
from incertidumbre41 import order_stat


def run(rows,cfg,mode='44'):
    scores,err,rapid = {},[],[]
    false = 0
    for r,z,seq,rest in rows:
        if mode=='41C':
            steps = old(seq,cfg['prior']['prior'])
        elif mode=='43':
            steps = previous(seq,cfg['prior'])
        else:
            steps = timeline(seq,z,rest,cfg,mode)
        e = list(steps)[-1]['event']
        if not e:
            continue
        if not r['T'] or e['at']<r['start']+r['T']-1.e-7:
            false += 1
            continue
        a = abs(e['t90']-r['T'])
        err.append(a)
        if e['branch']=='rápido':
            scores[r['seed']] = max(scores.get(r['seed'],0.),a/e['spread'])
            rapid.append(a)
    return dict(mode=mode,weight=cfg['weight'],limit=cfg['limit'],n=len(err),hits=sum(a<.5 for a in err),
                mae=float(np.mean(err)) if err else None,large=sum(a>=1. for a in err),fp=false,
                brief=len(rapid),brief_hits=sum(a<.5 for a in rapid)),scores


def select():
    dev = list(develop())
    base = dict(prior=reference(),weights=hashes(),weight=.8,limit=.006,factor=1.)
    before = [run(dev,base,m)[0] for m in ('41C','43','sin_rapido')]
    options = [run(dev,dict(base,weight=w,limit=b))[0]
               for b in (.005,.006,.007,.008) for w in (.6,.8,1.)]
    selected = min(options,key=lambda p:(p['fp'],p['large'],-p['hits'],p['mae'],p['limit']))
    cfg = dict(base,limit=selected['limit'],weight=selected['weight'])
    for p in before+options:
        print(*(p[k] for k in ('mode','weight','limit','n','hits','large','fp','brief','brief_hits')),round(p['mae'],3))
    print('Selección',selected,flush=True)
    save(ROOT/'desarrollo.json',dict(initial=[initial(dev,i) for i in range(3)],previous=before,
                                    options=options,selected=selected))
    cal,scores = run(develop('calibracion'),cfg)
    # La cobertura nominal es descriptiva y condicional a que el cruce sea real.
    n = len(scores)
    level = .90 if n>=9 else .80 if n>=4 else None
    factor = order_stat(scores.values(),level) if level else max(scores.values(),default=2.)
    cfg.update(factor=factor,calibration=dict(hands=n,level=level,summary=cal))
    print('Calibración',cfg['calibration'],factor,flush=True)
    save(ROOT/'politica.json',cfg)


if __name__=='__main__':
    select()
