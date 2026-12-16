"""Calibración de la propuesta inicial por mano. Los cinco bancos son desarrollo de B."""
import json
import sys
import numpy as np
from banco39 import frames as earlier
from banco40 import ROOT,frames,TEST
from observar39 import save
from politicaB40 import propose,sites,predictors,clock,policy,spread


def examples():
    for bank in ('ajuste','riesgo',*TEST):
        for r in (frames(bank) if bank in TEST else earlier(bank)):
            dest = ROOT/bank
            path = r['key']
            seq = json.loads((dest/'modelo'/(path+'.json')).read_text())
            with np.load(dest/'vistas'/(path+'.npz'),allow_pickle=False) as z:
                hist = json.loads(str(z['history']))
            for x,a,prior in sites(zip(seq,hist,strict=True)):
                branch = propose(x,a,prior)
                if not branch:
                    continue
                yield dict(seed=r['seed'],key=path,kind=r['kind'],branch=branch,x=x,
                           T=r['T'] or 0.,wait=x['m']['tick']-r['start']-(r['T'] or 0.))
                break


def fit(samples,penalty):
    if penalty==-1.:
        return dict(deficit=True)
    d = np.stack([np.r_[1.,predictors(r['x'])[1]] for r in samples])
    y = np.array([r['T']-clock(r['x'],None) for r in samples])
    reg = np.diag([.1]+[penalty]*(d.shape[1]-1))
    groups = np.array([r['seed'] for r in samples])
    balance = 1./(groups[:,None]==groups[None]).sum(1)
    beta = np.zeros(d.shape[1])
    for _ in range(24):
        w = balance/np.maximum(1.,abs(y-d@beta)/.70)
        beta = np.linalg.solve(d.T@(d*w[:,None])+reg,d.T@(y*w))
    return dict(bias=float(beta[0]),weights=beta[1:].tolist(),penalty=penalty)


def audit(rows,penalty):
    err = []
    for fold in range(6):
        learn = [r for r in rows if r['seed']%6!=fold]
        params = fit(learn,penalty) if penalty else None
        for r in rows:
            if r['seed']%6==fold:
                err.append((clock(r['x'],params)-r['T'],r))
    return err


def describe(err):
    v = np.array([e for e,r in err])
    return dict(n=len(err),mae=float(abs(v).mean()),hits=int((abs(v)<.5).sum()),
                bias=float(v.mean()),over1=int((abs(v)>=1.).sum()))


def train(seal):
    settings = policy()
    all_rows = list(examples())
    bad = [r for r in all_rows if not r['T'] or r['wait']<0.]
    rows = [r for r in all_rows if r['T'] and r['wait']>=0.]
    print('Rechazos de seguridad',[(r['key'],r['kind'],r['wait']) for r in bad])
    trials = {}
    for penalty in (0.,-1.,8.,24.,64.):
        err = audit(rows,penalty)
        report = dict(all=describe(err),slow=describe([(e,r) for e,r in err if r['T']>10.]),
                      immediate=describe([(e,r) for e,r in err if r['T']>10 and r['wait']<=4.5]))
        print(penalty,report['all'],report['immediate'])
        trials[str(penalty)] = report
    # Error absoluto en validación agrupada. No ponderar por número de visitas.
    selected = float(min(trials,key=lambda k:trials[k]['all']['mae']))
    err = audit(rows,selected)
    per_hand = {}
    for e,r in err:
        group = r['seed']
        per_hand[group] = max(per_hand.get(group,0.),abs(e)/spread(r['x']))
    factor = float(np.quantile(list(per_hand.values()),.90,method='higher'))
    cfg = dict(hashes=settings['hashes'],params=fit(rows,selected) if selected else None,
               selected=selected,factor=factor,hands=len(per_hand))
    if seal:
        assert not bad
        dest = ROOT/'politicaB.json'
        if dest.exists() and json.loads(dest.read_text())!=cfg:
            raise ValueError('Política ya fijada')
        save(ROOT/'desarrolloB.json',trials)
        save(dest,cfg)


if __name__=='__main__':
    train('--fijar' in sys.argv)
