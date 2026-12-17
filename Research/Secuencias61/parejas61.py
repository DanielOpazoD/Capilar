"""Una única tabla de índices positivos y negativos. Solo se usa para muestrear la pérdida."""
from collections import defaultdict
from pathlib import Path
from hashlib import sha256
import json
import numpy as np

def manifest(root):
    pairs=[];null=[];total=0
    for i in range(8):
        prefix=root/('entrena'+str(i))
        rows=json.loads(prefix.with_suffix('.json').read_text())
        v=np.load(prefix.with_suffix('.npz'))['index']
        d=defaultdict(lambda:[[],[]])
        for j,k in enumerate(v):
            r=rows[k]
            d[r['seed']][int(r['T'] is None)].append(j+total)
            if r['kind']=='nulo':null.append(j+total)
        for pos,neg in d.values():
            pairs.extend([i,j] for i in pos for j in neg)
        total+=len(v)
    return dict(indices=pairs,null=null,par=[sha256((root/'gpu'/f'par{i}-0.npz').read_bytes()).hexdigest()
                                 for i in range(3)])
