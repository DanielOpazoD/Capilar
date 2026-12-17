"""Comparación previa con ajuste fuera de muestra, agrupando las divisiones por mano."""
from banco55 import ROOT
from muestras55 import dev,NAMES
from candidato54 import decide
from calibrar55 import apply
import numpy as np,sys
def assess(t,inputs):
    ok = t[:,2]==1.
    for tag,subset in [('todas',ok),('pausa',ok&(t[:,7]==1)),('luz',ok&(t[:,6]==1))]:
        err = (t[:,5]-t[:,4])[subset]
        if not len(err):
            continue
        out = [np.zeros_like(err)]
        for key in inputs:
            r = inputs[key][subset]
            out += [r[:,1],.5*r[:,0]+.5*r[:,1],r[:,0]]
        q = abs(err[:,None]+np.stack(out,1))
        print(tag,len(q),(q<.50).sum(0),np.mean(q,0).round(3))
def crossval():
    out = {}
    for name in ('previo','temporal','espacio','curva','onda'):
        with np.load(ROOT/f'oof-{name}.npz') as f:
            out[name] = f['out']
            t = f['t']
    assess(t,out)
if __name__=='__main__':
    crossval()
    for k in ('piloto','ensayo'):
        rows = dev(k)
        apply([r['reader'] for r in rows],NAMES)
        seq = []
        for r in rows:
            m = r['reader']
            e,d = decide(m)
            if e and 'index' in d and r['T'] and e['at']>=r['T']+r['start']-1.e-7:
                j = d['index']
                if m['estimaciones'][j]:
                    seq.append(([r['seed'],j,1,1,r['T'],e['t90'],r['spec'],r['group']=='retoma'],m['estimaciones'][j]))
        assess(np.array([a for a,b in seq]),{k:np.array([b[k]['resid'] for a,b in seq]) for k in NAMES})
