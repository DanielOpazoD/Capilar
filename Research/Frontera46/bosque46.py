"""Predicción tabular desde pesos numéricos. El respaldo de color no altera el reloj."""
import numpy as np
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from banco46 import ROOT
from optica46 import encode

FILE = ROOT/'modelos.npz'
DEPTH = 14

@lru_cache(None)
def load():
    sha = Path(__file__).with_name('modelos.sha256').read_text().split()[0]
    if sha256(FILE.read_bytes()).hexdigest()!=sha:
        raise ValueError('Pesos diferentes de los registrados en la ronda 46.')
    with np.load(FILE,allow_pickle=False) as z:
        return dict(z)

def forest(x,model,prefix):
    feat,cut,left,right,value,start = [model[prefix+k] for k in ('f','c','l','r','v','s')]
    n = len(x)
    ids = np.broadcast_to(start,(n,len(start)))
    rows = np.arange(n)[:,None]
    for _ in range(DEPTH):
        ids = np.where(x[rows,feat[ids]]<=cut[ids],left[ids],right[ids])
    return value[ids]

def infer(x,v,model):
    time = forest(x,model,'t')
    guard = forest(v,model,'g')
    return np.column_stack((time.mean(1),time[:,:,0].std(1),guard.mean(1),guard[:,:,0].std(1)))

def readings(s,ref,views,model):
    rows = []
    for v in views:
        pair = encode(s,ref,v,views)
        if pair is not None and pair[1] is not None:
            rows.append((v,*pair))
    if not rows:
        return []
    x,y = [np.asarray([w[i] for w in rows],dtype='f') for i in [1,2]]
    return [(u[0],z) for u,z in zip(rows,infer(x,y,model),strict=True)]
