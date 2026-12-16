"""Extraer una serie por observación legible utilizando solo el ancla propuesta."""
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path
from hashlib import sha256
import sys

import numpy as np

from seguir32 import sample, localize, load, pose, anchor, observe_samples, usable, features, identity


def series(path,work):
    frames = sample(path)
    z = localize(frames,load(work/'partes32.pt'))
    if z is None:
        return None
    tip = anchor(frames[1][-1],z)
    if tip is None:
        return None
    o = observe_samples(frames,pose(work.parent/'r24'),anchor=tip)
    if usable(o) and not identity(o,z):
        return path.stem,features(o),sha256(path.read_bytes()).hexdigest()


def extract(work,bank):
    paths = sorted((work/bank/'clips').glob('*.mp4'))
    with ProcessPoolExecutor(8) as p:
        data = [v for v in p.map(partial(series,work=work),paths,chunksize=4) if v is not None]
    keys,x,digest = zip(*data,strict=True)
    np.savez(work/bank/'series.npz',keys=keys,x=np.stack(x),digest=digest)
    print(bank,len(keys),len(paths),flush=True)


if __name__=='__main__':
    for k in sys.argv[2:]:
        extract(Path(sys.argv[1]),k)
