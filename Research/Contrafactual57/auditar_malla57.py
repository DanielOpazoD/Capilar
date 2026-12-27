"""Análisis descriptivo adicional. No cambia cortes ni selecciona lectores."""
import numpy as np
from banco57 import OUT,HERE,save,pool_init
from patrones57 import source,infer,GRIDS,seal

def main():
    pool_init()
    h = seal()
    z,q = source('reserva')
    models = infer(z)['tejido']
    labels = q['label']
    pos,neg = labels!=1,labels==1
    def point(u,p):
        return [int(np.sum(u&p&pos)),int(np.sum(u&p&neg))]
    id0 = np.unique(z['seed'])
    ix = np.searchsorted(id0,q['seed'])
    n = len(id0)
    draws = np.random.default_rng(57587).multinomial(n,np.full(n,1./n),size=5000)
    def per_hand(b):
        return np.bincount(ix,b,minlength=n)
    def interval(diff):
        k = per_hand(pos)
        return np.percentile((draws@per_hand(diff))/(draws@k),[2.5,97.5]).tolist()
    fixed,adapt = [models[k] for k in ('fija49','adaptativa49')]
    out = dict(seal=h,comparable={},detalle={})
    for k,(s,t) in models.items():
        out['detalle'][k] = dict(aciertos_completa=int(((s>t)&(labels==0)).sum()),
            aciertos_parcial=int(((s>t)&(labels==2)).sum()))
        out['comparable'][k] = dict(comun_095=point(s>.95,True),comun_097=point(s>.97,True))
    d1 = adapt[0]>adapt[1]
    d0 = fixed[0]>fixed[1]
    out['sensibilidad'] = dict(delta=float((d1[pos].mean()-d0[pos].mean())),
        ganadas=int((d1&~d0&pos).sum()),perdidas=int((d0&~d1&pos).sum()),ci=interval((d1*1.-d0)*pos))
    save(HERE/'datos/ControlDensidad.json',out)
    print(out)

if __name__=='__main__':
    main()
