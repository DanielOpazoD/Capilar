"""Selección en desarrollo. El banco de calibración solo da la amplitud del intervalo."""
from collections import defaultdict
import json
import numpy as np
from scipy.optimize import minimize
from campos35 import ROOT
from predecir35 import fingerprint
from red35 import BRANCHES
from laboratorio35 import gather,join,pairs,save,report
from decidir35 import CLOCKS,signals,predict,design,blend


def fit(data):
    rows=[r for r in data if not r['rep'] and r['T'] and 'obs' in r and r['obs']['admit']]
    y=signals(join(rows))[0]
    t=np.array([r['T'] for r in rows])
    idx={r['key']:i for i,r in enumerate(rows)}
    links=[(idx[a['key']],idx[b['key']]) for a,b in pairs(rows,'adyacentes')]
    left,right=np.array(links).T
    x,w=design(y)
    n=y.shape[1]
    wt=(1.+.30*(t>=6.))
    wt/=wt.sum()
    def unpack(a):
        return dict(coef=a[:2*n].reshape(2,n).tolist(),offset=a[2*n:].tolist())
    def cost(a):
        matrix=a[:2*n].reshape(2,n)
        offs=a[-2:]
        error=(matrix*x).sum((1,2))+w@offs-t
        change=error[right]-error[left]
        match=np.sqrt(error**2+.06)-.27*np.exp(-.5*(error/.44)**2)
        reg=.023*(matrix**2).sum()+.021*np.diff(matrix,axis=0).ravel().dot(np.diff(matrix,axis=0).ravel())
        return float(wt@match+.18*np.sqrt(.05+change**2).mean()+reg+.024*(offs**2).sum())
    r=minimize(cost,np.r_[np.full(2*n,1./n),0.,0.],method='SLSQP',
               bounds=[(0.,1.)]*(2*n)+[(-.40,.40)]*2,
               constraints={'type':'eq','fun':lambda a:a[:2*n].reshape(2,n).sum(1)-1.},
               options={'ftol':1.e-9,'maxiter':220})
    if not r.success:
        raise RuntimeError(r.message)
    return unpack(r.x)


def select():
    rows=gather('elige')
    use=[r for r in rows if 'obs' in r and r['T'] and not r['rep'] and r['obs']['admit']]
    for i in range(5):
        sub=[r for r in use if r['group']%5==i]
        p=fit([r for r in use if r['group']%5!=i])
        y=signals(join(sub))[0]
        for r,v,j in zip(sub,y,blend(y,p),strict=True):
            r.update({k:float(t) for k,t in zip(CLOCKS,v,strict=True)},joint=float(j))
    val={k:report(use,k) for k in (*CLOCKS,'joint')}
    p=fit(rows)
    # Las familias intensas solo participan en el límite fotométrico.
    data=[r for r in rows+gather('focos') if 'obs' in r and not r['rep']]
    q=join(data)
    _,light,proof,_=signals(q)
    pos=np.array([bool(r['T']) for r in data])
    seen=q['admit']
    # Exigir desacuerdo de la red con la presencia de tejido. Conservar todas
    # las recuperaciones de desarrollo con un margen adicional respecto al corte.
    p['floor']=min(0.,float(proof[seen&pos&light].min(initial=1.))-.15)
    veto=light&(proof<p['floor'])
    def rates(mask):
        return dict(tested=int(mask.sum()),positive=int((mask&pos).sum()),
                    fp=int((mask&~pos&seen).sum()),blocked=int((mask&~pos&veto&seen).sum()),
                    lost=int((mask&pos&seen&veto).sum()),glare=int((mask&~pos&veto).sum()))
    gate={b:rates(np.array([r['bank']==b for r in data])) for b in ('elige','focos')}
    p.update(clocks=list(CLOCKS),models={b:fingerprint(b) for b in BRANCHES})
    save(ROOT/'eleccion.json',dict(oof=val,gate=gate))
    save(ROOT/'previa.json',p)
    print('Elección',[(k,d['hits'],round(d['mae'],3)) for k,d in val.items()],flush=True)
    print('Pesos',p['coef'],p['offset'],'veto',p['floor'],gate,flush=True)


def calibrate():
    p=json.loads((ROOT/'previa.json').read_text())
    rows=[r for r in gather('ajusta') if 'obs' in r and not r['rep']]
    q=join(rows)
    out=predict(q,p)
    # Una maniobra preasignada por familia, con independencia del error.
    errors=[]
    for j,r in enumerate(rows):
        target=('rapido','medio','largo','a','b','c')[r['group']%6]
        if r['kind']==target and out['admit'][j]:
            errors.append(abs(out['value'][j]-r['T'])/out['radius'][j])
    rank=int(np.ceil(.9*(len(errors)+1)))
    if rank>len(errors):
        raise ValueError('Sin suficientes familias de calibración')
    p['factor']=float(np.sort(errors)[rank-1])
    p['families']=len(errors)
    save(ROOT/'politica.json',p)
    print('Intervalo',len(errors),p['factor'],flush=True)


if __name__=='__main__':
    import sys
    for task in sys.argv[1:] or ['elegir','calibrar']:
        {'elegir':select,'calibrar':calibrate}[task]()
