"""Anatomía retrospectiva de la pérdida de precisión entre 27 y 28D."""
from pathlib import Path
import json
import sys
import numpy as np
from replicar_final28 import EXAMS
from recuperacion28 import register
from datos28 import TOTAL
from evaluar26 import read,avg,q

METHODS=('combined','plain','pulp','x','joint','prior','pOnly','sOnly',
         'fixed','adapted','context','transient','clean')


def summaries(rows):
    t=np.array([r['cfg']['t90'] for r in rows])
    v={k:np.array([r['p'][k] for r in rows]) for k in METHODS}
    errors={k:a-t for k,a in v.items()}
    a,b=errors['combined'],errors['clean']
    won=(abs(a)>=.5)&(abs(b)<.5)
    lost=(abs(a)<.5)&(abs(b)>=.5)
    early=b<=-.5
    d=np.array([r['releaseError'] for r in rows])
    return dict(n=len(t),won=int(won.sum()),lost=int(lost.sum()),
                lostEarly=int((lost&early).sum()),lostLate=int((lost&~early).sum()),
                early=int(early.sum()),late=int((b>=.5).sum()),
                earlier=int((b<a).sum()),pairedShift=avg(b-a),cleaningShift=avg(b-errors['transient']),
                releaseBias=avg(d),releaseMAE=avg(abs(d)),releaseP90=q(abs(d),.9),
                trackingMinimum=q([r['last'] for r in rows],0.),
                totalShiftOnLoss=avg((b-a)[lost]),releaseOnLoss=avg(abs(d[lost])),
                methods={k:dict(mae=avg(abs(e)),bias=avg(e),hits=int(sum(abs(e)<.5)),
                                median=q(e),p90=q(abs(e),.9)) for k,e in errors.items()})


def evaluate(h,out):
    register()
    rows=[]
    for s in EXAMS:
        truth=read(h/s/'truth.jsonl',TOTAL[s])
        pred=read(h/s/'pred28D.jsonl',TOTAL[s])
        for k,r in truth.items():
            p=pred[k]
            if 'clean' not in p or r['control']:
                continue
            with np.load(h/s/'cache'/(k+'.npz')) as data:
                if str(data['digest'])!=r['hash'] or p['hash']!=r['hash']:
                    raise ValueError('Predicción sin video correspondiente')
                r.update(p=p,releaseError=float(data['onset']-r['onset']),bank=s,last=float(data['t'][-1]))
            rows.append(r)
    slow=[r for r in rows if r['cfg']['t90']>=6.]
    result=dict(slow=summaries(slow),
                duration={k:summaries([r for r in rows if a<=r['cfg']['t90']<b])
                          for k,a,b in [('short',0,3),('medium',3,6),('six',6,6.5),
                                        ('sixHalf',6.5,7),('seven',7,20)]},
                source={s:summaries([r for r in slow if r['bank']==s]) for s in EXAMS},
                shape={str(k):summaries([r for r in slow if r['cfg']['shape']==k]) for k in (0.,.85,1.,1.65)})
    (out/'Diagnostico.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print({k:v for k,v in result['slow'].items() if k!='methods'})
    print([(k,r['hits'],r['bias']) for k,r in result['slow']['methods'].items()])


if __name__=='__main__':
    evaluate(*map(Path,sys.argv[1:3]))
