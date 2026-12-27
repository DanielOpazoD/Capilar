"""Prueba auxiliar ciega a la salida de 54, sin relación con el permiso para emitir T90."""
from pathlib import Path
from hashlib import sha256
from collections import defaultdict
import json,csv,sys
import numpy as np
from sklearn.ensemble import ExtraTreesClassifier,ExtraTreesRegressor
from sklearn.metrics import roc_auc_score
from banco54 import ROOT,HERE,OUT
from gradiente54 import DIMS

NAMES = ['global','zonas','vecinos']

def read(k):
    with np.load(ROOT/f'gradientes-{k}.npz') as f:
        h = sha256((HERE/'gradiente54.py').read_bytes()+(HERE/'mapas54.py').read_bytes()).hexdigest()
        assert str(f['digest'])==h
        data = json.loads(str(f['meta']))
        keys = ('hand','key','kind','glare','y')
        return dict(x=f['x'],n=int(f['n'].item()),**{k:np.array(y) for k,y in zip(keys,zip(*data))})

def ci(arms,d):
    # El mismo remuestreo de manos para las tres representaciones.
    hands,ix = np.unique(d['hand'],return_inverse=True)
    m = len(hands)
    weights = np.random.default_rng(542003).multinomial(m,np.full(m,1./m),size=2000)
    yes = d['y']>0.
    samples = []
    for _,(s,t,_) in arms.items():
        order = np.argsort(s)
        starts = np.r_[0,np.flatnonzero(np.diff(s[order]))+1]
        errors = abs(t-d['y'])
        values = []
        for chunk in np.array_split(weights,20):
            w = chunk[:,ix]
            a = np.add.reduceat((w*yes)[:,order],starts,axis=1)
            b = np.add.reduceat((w*~yes)[:,order],starts,axis=1)
            auc = (a*(b.cumsum(1)-.5*b)).sum(1)/(a.sum(1)*b.sum(1))
            mae = ((w*yes)*errors).sum(1)/(w*yes).sum(1)
            values.append(np.c_[auc,mae])
        samples.append(np.vstack(values))
    out = {}
    for i,j in [(0,1),(1,2),(0,2)]:
        q = np.percentile(samples[j]-samples[i],[2.5,97.5],axis=0)
        out[NAMES[j]+' - '+NAMES[i]] = dict(auc=q[:,0].tolist(),mae=q[:,1].tolist())
    return out

def report(d,s,t,cut):
    y = d['y']
    ok = y>0.
    score = s>=cut
    def timed(mask):
        e = abs(t[mask]-y[mask])
        return dict(n=len(e),hits=int((e<.50).sum()),mae=float(e.mean()) if len(e) else None)
    pairs = defaultdict(dict)
    for i,k in enumerate(d['kind']):
        if k=='parcial' or (k=='reanuda' and ok[i]):
            pairs[(d['hand'][i],d['glare'][i])][k] = i
    p = [(a['reanuda'],a['parcial']) for a in pairs.values() if len(a)==2]
    dif = np.array([s[i]-s[j] for i,j in p])
    return dict(auc=float(roc_auc_score(ok,s)),threshold=float(cut),
        tp=int((ok&score).sum()),fp=int((~ok&score).sum()),time=timed(ok),
        paired=dict(n=len(dif),correct=int((dif>0).sum()),ties=int((dif==0).sum())),
        light={str(k):timed(ok&(d['glare']==k)) for k in [0,1]},
        types={k:dict(n=int((d['kind']==k).sum()),fp=int(((d['kind']==k)&~ok&score).sum()),
                  time=timed(ok&(d['kind']==k))) for k in sorted(set(d['kind']))})

def main():
    d = {k:read(k) for k in ('examen','transferencia','piloto','principal','variable')}
    assert sum(len(set(v['hand'])) for v in d.values())==len(set(np.concatenate([v['hand'] for v in d.values()])))
    x,y = [np.concatenate([d[k][col] for k in ('examen','transferencia')]) for col in ('x','y')]
    conf = dict(n_estimators=192,max_depth=14,max_features=.24,min_samples_leaf=6,random_state=547513,n_jobs=2)
    arms = {k:{} for k in ('principal','variable')}
    cal = d['piloto']
    for name,n in zip(NAMES,DIMS):
        cls = ExtraTreesClassifier(**conf).fit(x[:,:n],y>0.)
        reg = ExtraTreesRegressor(**conf).fit(x[y>0.,:n],y[y>0.])
        cutoff = np.quantile(cls.predict_proba(cal['x'][cal['y']==0.,:n])[:,1],.99)
        for k,b in arms.items():
            a = d[k]['x'][:,:n]
            b[name] = cls.predict_proba(a)[:,1],reg.predict(a),cutoff
        print(name,flush=True)
    result = dict(data={k:dict(total=v['n'],used=len(v['y']),yes=int((v['y']>0.).sum()),
                    hands=len(set(v['hand']))) for k,v in d.items()})
    with (OUT/'Gradientes.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w = csv.writer(f)
        w.writerow(['replica','mano','video','escena','reflejo','cruce_en_ventana']+
                   [name+'_'+s for name in NAMES for s in ('score','T90_experimental','positivo')])
        for k,b in arms.items():
            a = d[k]
            result[k] = {name:report(a,*p) for name,p in b.items()}
            result[k]['ci'] = ci(b,a)
            for i,h in enumerate(a['hand']):
                w.writerow([k,h,a['key'][i],a['kind'][i],a['glare'][i],a['y'][i] or None]+
                     [v for s,t,c in b.values() for v in (s[i],t[i],bool(s[i]>=c))])
    (HERE/'datos'/'Gradientes.json').write_text(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
    print(result['data'])

if __name__=='__main__':
    main()
