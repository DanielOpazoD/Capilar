"""Relojes condicionales sobre color y textura. El veto de reposo va por separado."""
from functools import lru_cache
from hashlib import sha256
import numpy as np
from reloj49 import forest
from banco52 import HERE,ROOT
from cinetica52 import describe

LABELS = ('continua','reanuda','sin cierre','activa','artefacto')

@lru_cache(None)
def model():
    h,name = (HERE/'pesos.sha256').read_text().strip().split()
    path = ROOT/name
    if sha256(path.read_bytes()).hexdigest()!=h:
        raise ValueError('Verificar los pesos de la ronda 52')
    with np.load(path,allow_pickle=False) as src:
        return dict(src)

def predict(batch):
    x,f,a = describe(batch)
    params = model()
    state = forest(x,params,'m').mean(1)
    early = forest(f,params,'c')
    late = forest(f,params,'r')
    # El clasificador de confirmación usa los dos sitios y tres perturbaciones
    # del color de reposo. Solo puede posponer o vetar, nunca ajustar segundos.
    gates = np.stack([forest(np.c_[x,batch['g'][:,0,j]],params,'v').mean(1) for j in range(3)],1)
    def center(y):
        return .75*np.median(y,1)+.25*np.mean(y,1)
    return dict(state=state,continuous=center(early),resume=center(late),dev_c=np.std(early,1),
        dev_r=np.std(late,1),veto=np.min(gates,1),v0=gates[:,0],strength=a[:,0],kink=a[:,1],
        drop=a[:,2],amplitude=a[:,3],noise=a[:,4],shine=a[:,5],local=a[:,6],discord=a[:,7])

def all_outputs(batch):
    if batch is None:
        return []
    out = []
    for i in range(0,len(batch['at']),96):
        part = {k:a[i:i+96] for k,a in batch.items()}
        p = predict(part)
        for k in range(len(part['at'])):
            out.append({name:(v[k].tolist() if name=='state' else float(v[k])) for name,v in p.items()})
    return out
