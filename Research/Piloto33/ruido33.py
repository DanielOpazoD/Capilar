"""Control independiente sugerido por Neon. Todas las verificaciones usan las mismas familias."""
import json
import numpy as np
from contraste33 import ROOT,inferred,measure,pairs,checksum
from datos33 import records,save


def assess(rows,codec,w):
    # Las dos colecciones ya tienen valores por archivo. Solo aquí se arma el contraste.
    def y(r):
        a=r['total']
        return a+w*np.clip((a-6.40)/1.60,0.,1.)*(r['candidate']-a)
    lookup={r['group']:r for r in codec}
    by={}
    for r in rows:
        by.setdefault(r['group'],{})[r['kind']]=r
    delta=[]
    changes=0
    for g,f in by.items():
        a,b,c,d,e=[f[k] for k in ('base','tardia','inicio','ruido')]+[lookup[g]]
        changes+=int(('total' in a)!=('total' in e))
        if all('total' in z for z in (a,b,c,d,e)):
            delta.append([b['T']-a['T'],y(b)-y(a),y(c)-y(a),y(d)-y(a),y(e)-y(a)])
    x,d,i,n,q=np.asarray(delta).T
    slope=float(x@d/(x@x))
    rms=lambda a:float(np.sqrt(np.mean(a*a)))
    scales=dict(residual=float(np.std(d-slope*x,ddof=1)),compression=rms(q),inverse=rms(i),noise=rms(n))
    return dict(n=len(d),changes=changes,slope=slope,order=int(sum(d>0)),correlation=float(np.corrcoef(x,d)[0,1]),
                sigma=scales,equivalent={k:v/abs(slope) for k,v in scales.items()})


def run():
    from evaluar33 import run as evaluate
    from decidir33 import load
    from red33 import ensemble
    from series33 import signals
    from contraste33 import NEW,NAME
    choice=json.loads((ROOT/'politicaB.json').read_text())
    assert checksum()==choice['weights']
    rows=inferred('confirma')
    codec=evaluate('codec',load())
    originals=records('confirma')
    second={r['seed']:r for r in records('codec').values()}
    for r in originals.values():
        if r['kind']=='base':
            assert {k for k,v in r.items() if second[r['seed']][k]!=v}=={'crf','key','sha256'}
    data=signals('codec')
    preds=ensemble(ROOT,NAME,data['raw'],NEW)[:,0]
    by=dict(zip(data['keys'][data['reasons']==''],preds,strict=True))
    for r in codec:
        if 'total' in r:
            r['candidate']=float(by[r['key']])
    a=assess(rows,codec,0.)
    b=assess(rows,codec,choice['selected'])
    checks={k:b['equivalent'][k]<v for k,v in a['equivalent'].items()}
    checks.update(order=b['order']>a['order'],correlation=b['correlation']>a['correlation'])
    save(ROOT/'ruidoB.json',dict(reference=a,candidate=b,checks=checks,allPassed=all(checks.values())))
    print(a,b)


if __name__=='__main__':
    import torch
    torch.set_num_threads(2)
    run()
