"""Reejecutar Capilar 25 en las mismas observaciones registradas en 24."""
import sys
import json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import protegido25


def one(path):
    with np.load(path) as f:
        obs = dict(f)
    decision = protegido25.protected(obs,protegido25.SENSOR,protegido25.MODELS)
    return dict(key=path.stem,hash=str(obs['digest']),old=decision.get('value'),
                why=decision['reason'])


def generate(folder,root):
    files = sorted((folder/'cache').glob('*.npz'))
    if not files:
        raise ValueError('Sin archivos')
    with ProcessPoolExecutor(6,initializer=protegido25.init,initargs=(root,)) as pool, (folder/'anterior.jsonl').open('x') as out:
        for row in pool.map(one,files,chunksize=8):
            print(json.dumps(row,allow_nan=False),file=out)
    print(folder.name,len(files),flush=True)


if __name__=='__main__':
    for split in sys.argv[3:]:
        generate(Path(sys.argv[1])/split,Path(sys.argv[2]))
