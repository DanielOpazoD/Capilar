"""Sondas idénticas por malla y cadencia. El veto se aprende por separado."""
from pathlib import Path
from hashlib import sha256
import numpy as np
from banco50 import HERE,ROOT
from rasgos50 import MODES
from reloj49 import forest

def summarize(d,models):
    t,sd = [],[]
    for j,model in enumerate(models):
        outputs = forest(d['x'][:,j],model,'t')
        t.append(.5*(np.median(outputs,axis=1)+np.mean(outputs,axis=1)))
        sd.append(np.std(outputs,axis=1))
    judge = models[-1]
    scores = np.stack([forest(np.c_[d['x'][:,14],d['g'][:,i]],judge,'p').mean(1)
                for i in range(3)],axis=1)
    return dict(t=np.stack(t,axis=1),sd=np.stack(sd,axis=1),scores=scores)

def load():
    m = []
    for line in (HERE/'pesos.sha256').read_text().splitlines():
        h,name = line.split()
        path = ROOT/name
        assert sha256(path.read_bytes()).hexdigest()==h
        with np.load(path,allow_pickle=False) as u:
            m.append(dict(u))
    assert len(m)==len(MODES)
    return m
