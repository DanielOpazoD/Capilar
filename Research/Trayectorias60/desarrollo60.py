"""Resultados de desarrollo y controles de la mezcla, sin abrir ningún examen nuevo."""
import numpy as np
from banco60 import ROOT,HERE,save
from politica60 import blend,permit

def describe(k):
    with np.load(ROOT/('desarrollo-'+k+'.npz')) as z:
        c,a,y,g,post,sup,stats = [z[q] for q in 'c a y g post info neural'.split()]
    s,t,v,e,lit,at,on = y.T
    ok = (v>0)&(e>0)
    time,w,risk,hit = blend(c,a)
    assert np.isfinite(time).all() and np.allclose(w.sum(1),1.)
    benefit = permit(c,a,sup,stats,post,g)&(e<1)
    def stats_at(pred,take):
        good = take&(v>0)
        err = abs(t[good]-pred[good])
        return dict(n=int(take.sum()),fp=int((take&~good).sum()),hits=int((err<.5).sum()),
                    mae=float(err.mean()) if len(err) else None)
    # Cambiar la asignación de mérito entre expertos dentro del mismo video.
    # Conservar la corrección de sesgo y el permiso.
    rng = np.random.default_rng(6051)
    null = []
    for _ in range(80):
        q = np.take_along_axis(w,np.argsort(rng.random(w.shape),axis=1),axis=1)
        z = c[:,0]+(.45*((c-c[:,:1])*q).sum(1)+1.10*a[:,0]-.075*np.clip((c[:,0]-1.5)/4.,0.,1.)).clip(-.54,.54)
        d = stats_at(z,ok)
        null.append([d['mae'],d['hits']])
    return dict(n=len(y),manos=len(set(s)),anterior=stats_at(c[:,0],ok),local=stats_at(time,ok),
        extra=stats_at(time,benefit),mediana=stats_at(c[:,-2],ok),
        sin_mezcla=stats_at(c[:,0]+(1.10*a[:,0]-.075*np.clip((c[:,0]-1.5)/4.,0.,1.)).clip(-.54,.54),ok),
        permutado=np.mean(null,axis=0).tolist(),pesos_medios=w[ok].mean(0).tolist(),
        por_banco={str(j-101):[stats_at(age,ok&(s//10000==j)) for age in (c[:,0],time)]
                  for j in range(156,161)})

if __name__=='__main__':
    result = {k:describe(k) for k in ('a0','b0')}
    save(HERE/'datos/Desarrollo.json',result)
    print(result['a0']['anterior'],result['a0']['local'],result['a0']['extra'])
