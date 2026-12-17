"""Distinguir el aporte de una segunda medición del de aprender su peso."""
import numpy as np
from collections import Counter
from candidato53 import CLOCKS

def metric(e):
    return dict(n=len(e),hits=int((e<.50).sum()),mae=float(e.mean()))

def clocks(rows):
    # Solo emisiones válidas comunes, con mapa y en el mismo fotograma.
    cases = [r for r in rows if r['predictions']['53']['ok'] and r['predictions']['54']['ok']
             and r['predictions']['53']['value']['at']==r['predictions']['54']['value']['at']
             and 'index' in r['diag'] and not r.get('corrected')]
    if not cases:
        return {}
    cases.sort(key=lambda r:r['seed'])
    info = [r['reader']['selection'][r['diag']['index']] for r in cases]
    y = np.array([r['T'] for r in cases])
    t = np.array([b['times'] for b in info])
    a,b = t[:,-2:].T
    z = np.array([u['visible'] for u in info])
    w = np.array([u['weight'] for u in info])
    learned = np.array([r['predictions']['54']['value']['t90'] for r in cases])
    assert np.allclose(a*(1.-w)+b*w,learned,atol=.0001)
    assert np.allclose(a,[r['predictions']['53']['value']['t90'] for r in cases],atol=.0001)
    fixed = .55*a+.45*b
    masked = np.where(z>=.75,fixed,a)
    table = np.c_[t,fixed,masked,learned]
    err = abs(table-y[:,None])
    labels = [*CLOCKS,'mezcla 53','malla','55 / 45','55 / 45 con veto','54']
    scores = {k:metric(e) for k,e in zip(labels,err.T,strict=True)}
    scores['mejor retrospectivo de diez'] = metric(err[:,:10].min(1))
    scores['mejor retrospectivo de dos familias'] = metric(err[:,10:12].min(1))
    rng = np.random.default_rng(54443)
    hands,idx,count = np.unique([r['seed'] for r in cases],return_inverse=True,return_counts=True)
    def difference(v):
        stats = np.zeros((len(hands),3))
        e = abs(v-y)
        test = abs(learned-y)
        np.add.at(stats,idx,np.c_[test-e,(test<.50).astype(float)-(e<.50),np.ones(len(y))])
        n = len(hands)
        draws = rng.multinomial(n,np.full(n,1./n),size=5000)@stats
        draws[:,0] /= draws[:,2]
        return dict(mae=float((test-e).mean()),hits=int(stats[:,1].sum()),
                    intervals=np.percentile(draws[:,:2],[2.5,97.5],axis=0).T.tolist())
    def mixing(mask):
        return {k:metric(abs(v[mask]-y[mask])) for k,v in zip(('53','malla','54'),(a,b,learned))} if mask.any() else {}
    result = dict(scores=scores,baseline=difference(a),constant=difference(fixed),gated=difference(masked),
        dominant={'malla':mixing(w>.50),'mezcla':mixing((w<=.50)&(w>0.)),'sin_cambio':mixing(w==0.)},
        separation={'cerca':mixing(abs(a-b)<=.50),'lejos':mixing(abs(a-b)>.50)})
    # Mantener los tiempos de ambos relojes. Desplazar solo los pesos, sin devolverlos a su mano.
    # Comparación descriptiva. Sin usarla como una prueba de significación.
    if len(idx)>2*max(count):
        stats = []
        for _ in range(1000):
            order = np.argsort(rng.random(len(hands))[idx],kind='stable')
            j = np.roll(order,int(rng.integers(max(count),len(idx)-max(count)+1)))
            assert (idx[order]!=idx[j]).all()
            q = abs(a[order]+w[j]*(b[order]-a[order])-y[order])
            stats.append([q.mean(),(q<.5).sum()])
        result['other_hand'] = np.percentile(stats,[2.5,50.,97.5],axis=0).T.tolist()
    return result
