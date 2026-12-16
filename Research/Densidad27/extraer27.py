"""Entrada ciega. Comprueba identidad y guarda por separado las dos representaciones."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
import numpy as np
import optica27


def one(path):
    with np.load(path) as f:
        o=dict(f)
    if not optica27.valid(o):
        return None
    state=optica27.decompose(o)
    x=optica27.encode(state)
    audit=optica27.audit_reference(o,state)
    plain=optica27.encode(optica27.decompose(o,False))
    return path.stem,str(o['digest']),x,plain,[audit[k] for k in ('initial','gain','remaining','usable','rank')]


def extract(root,src,s):
    paths=sorted((src/s/'cache').glob('*.npz'))
    if not paths or (root/(s+'.npz')).exists():
        raise ValueError('No hay observaciones o ya se ha procesado '+s)
    with ProcessPoolExecutor(6) as pool:
        samples=[v for v in pool.map(one,paths,chunksize=6) if v is not None]
    keys,hashes,x,plain,checks=zip(*samples)
    if not np.isfinite(x).all() or not np.isfinite(plain).all():
        raise ValueError('Valores no finitos')
    np.savez(root/(s+'.npz'),keys=keys,hashes=hashes,x=np.stack(x),plain=np.stack(plain),
             audit=np.array(checks,dtype=float))
    print(s,len(paths),len(x),x[0].shape,flush=True)


if __name__=='__main__':
    for split in sys.argv[3:]:
        extract(Path(sys.argv[1]),Path(sys.argv[2]),split)
