"""Mismas manos, misma verdad, cuatro renderizaciones. Evaluar el lector tardío sin atribuirle cifras de 60."""
from inferir62 import check,guard,forward,weights,HERE,old,save,ROOT,GROUPS
from decision62 import estimate,accept
from intervencion62 import SETS,load_arm
from evaluar61 import stats,score
from lectura61 import make_event
import json
import numpy as np

def report():
    check()
    config=json.loads((HERE/'Politica.json').read_text())['selected']
    arms={}
    for name in SETS:
        rows,z=load_arm(name)
        x=forward(z['x'],weights(GROUPS[config['family']]),old.DEVICE)
        v=estimate(x)
        yes=accept(v,guard(z),config)
        traces=np.full(len(rows),np.nan)
        emitted=[None]*len(rows)
        for j,i in enumerate(z['index']):
            traces[i]=v['estimate'][j]
            if yes[j]:emitted[i]=make_event(rows[i],v,j)
        arms[name]=(rows,traces,emitted)
    rows,base,ref=arms[SETS[0]]
    truth=np.array([v['T'] or -1. for v in rows])
    common=(truth>0.)&np.isfinite([v[1] for v in arms.values()]).all(0)
    assert len(truth)==192 and common.any()
    result={}
    for name,(r,vec,events) in arms.items():
        assert [(a['seed'],a['j'],a['T']) for a in rows]==[(a['seed'],a['j'],a['T']) for a in r]
        errors=np.abs(vec[common]-truth[common])
        diff=np.abs(vec[common]-base[common])
        both=np.array([a is not None and b is not None for a,b in zip(ref,events)])
        result[name]=dict(visible=int(np.isfinite(vec).sum()),paired=int(common.sum()),
            forcedMAE=float(errors.mean()),forcedHit=int((errors<.5).sum()),forcedShift=float(np.median(diff)),
            emitted=stats([(a,score(a,e)) for a,e in zip(r,events)]),
            both=int(both.sum()),unstable=int(((np.abs(vec-base)>=.25)&both).sum()))
    save(HERE/'Pares.json',result)
    print({k:(round(v['forcedMAE'],3),v['emitted']['valid'],v['emitted']['fp']) for k,v in result.items()})
if __name__=='__main__':report()
