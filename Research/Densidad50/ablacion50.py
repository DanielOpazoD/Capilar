"""Análisis posterior. Mantener el criterio de cierre o la estimación de tiempo por separado."""
import json
import numpy as np
from sklearn.ensemble import ExtraTreesClassifier
from preparar50 import dataset
from banco50 import OUT,ROOT,HERE
from reloj49 import DEPTH
from rasgos50 import MODES
from candidato50 import VIEWS

def study():
    d,rows,_ = dataset('examen')
    u,r,_ = dataset('sensor')
    v,q,_ = dataset('replica')
    x = np.concatenate([u['x'],v['x']])
    g = np.concatenate([u['g'],v['g']])
    y = np.asarray([a['T'] or 0. for a in r+q])
    mask = np.concatenate([u['has'],v['has']])&(y<9.75)
    tests = np.array([a['T'] or 0. for a in rows])
    ready = np.array([r['start'] for r in rows])+tests
    pool = np.array([r['reason']=='recuperación ambigua' and r['score']>=.98 and
             not r['predictions']['49']['value'] for r in rows])&d['has']
    with np.load(ROOT/'estimaciones.npz',allow_pickle=False) as z:
        t,sd,scores = (z[k] for k in ('t','sd','scores'))
    confirmed = pool&(scores.min(1)>=.90)&(sd[:,14]<1.45)&(np.std(t[:,VIEWS],axis=1)<.30)
    assert sum(confirmed)==19
    def result(sel,clock):
        sel = sel&(clock>0.)&(clock<=d['at']-d['onset'])
        good = sel&(tests>0.)&(ready<=d['at']+1.e-7)
        e = abs(clock[good]-tests[good])
        return dict(n=int(sel.sum()),ok=int(good.sum()),fp=int((sel&~good).sum()),
                    hit=int((e<.5).sum()),error=float(e.mean()) if len(e) else None)
    clock = np.median(t[:,VIEWS],axis=1)
    fixed = {k:result(confirmed,t[:,j]) for j,k in enumerate(MODES)}
    tries = dict(solo49_sin_veto_nuevo=result(pool,clock),completo=result(confirmed,clock))
    for j in (1,11,13,14):
        if j!=14:
            clf = ExtraTreesClassifier(n_estimators=384,max_features=.25,max_depth=DEPTH,
                      min_samples_leaf=2,n_jobs=5,random_state=5010)
            clf.fit(np.c_[x[:,j],g[:,0]][mask],y[mask]>0.)
            vote = np.stack([clf.predict_proba(np.c_[d['x'][:,j],d['g'][:,i]])[:,1] for i in range(3)],axis=1)
        else:
            vote = scores
        allowed = pool&(vote.min(1)>=.90)&(sd[:,j]<1.45)
        tries[MODES[j]] = result(allowed,t[:,j])
    ix = np.where(confirmed&(abs(clock-tests)>=.5))[0]
    errors = []
    for i in ix:
        estimates = t[i,list(VIEWS)]
        errors.append(dict(seed=rows[i]['seed'],variant=rows[i]['variant'],actual=tests[i],
            estimate=float(clock[i]),low=float(estimates.min()),high=float(estimates.max()),
            spread=float(estimates.std()),all_one_side=bool((estimates>tests[i]).all() or (estimates<tests[i]).all())))
    out = dict(same_selection=fixed,decisions=tries,errors=errors)
    for root in [HERE/'datos',OUT]:
        (root/'Ablacion50.json').write_text(json.dumps(out,allow_nan=False,ensure_ascii=False,indent=1)+'\n')
    print(tries,flush=True)
    print(fixed['5x5-31'],fixed['5x5-todos'],fixed['17x17-todos'],sum(e['all_one_side'] for e in errors))

if __name__=='__main__':
    study()
