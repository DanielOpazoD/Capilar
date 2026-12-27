"""Distinguir pérdidas por seguimiento de filas perdidas del entrenamiento."""
from pathlib import Path
import json
import sys
from hashlib import sha256
from collections import Counter
import numpy as np
from campo26 import valid
from evaluar26 import read

EXPECTED={'aprender':1440,'contraste':576,'luces':1600,'umbral':360}


def verify(root,split,digests=True):
    n=EXPECTED[split]
    part=root/split
    rows=read(part/'truth.jsonl',n)
    with np.load(root/(split+'.npz')) as f:
        keys=f['keys'].tolist()
        x=f['x']
        hashes=f['hashes'].tolist()
    if x.shape!=(len(keys),201,79) or not np.isfinite(x).all() or len(set(keys))!=len(keys) or len(hashes)!=len(keys):
        raise ValueError('Secuencias incompletas o duplicadas')
    actual={p.stem for p in (part/'cache').glob('*.npz')}
    if actual!=rows.keys():
        raise ValueError('Observaciones sin vídeo u observaciones ausentes')
    bykey=dict(zip(keys,hashes))
    if not set(keys)<=actual:
        raise ValueError('Descriptores sin archivo')
    missing=[]
    for k,r in rows.items():
        with np.load(part/'cache'/(k+'.npz')) as f:
            has=valid(f)
            if r['hash']!=str(f['digest']) or (k in bykey)!=has or (has and r['hash']!=bykey[k]):
                raise ValueError('Filas incompatibles')
        if digests and r['hash']!=sha256((part/'clips'/(k+'.mp4')).read_bytes()).hexdigest():
            raise ValueError('Vídeo corrompido')
        if not has:
            missing.append(r)
    allgroups=Counter(r['group'] for r in rows.values())
    lost=Counter(r['group'] for r in missing)
    def band(r):
        return 'nulo' if r['control'] else str(int(r['cfg']['t90']))
    return dict(total=n,valid=len(keys),missing=len(missing),groups=len(allgroups),
                complete=len(allgroups)-len(lost),partial=sum(n<allgroups[k] for k,n in lost.items()),
                absent=sum(n==allgroups[k] for k,n in lost.items()),
                byTime=dict(Counter(map(band,rows.values()))),missingTime=dict(Counter(map(band,missing))),
                missingVariant=dict(Counter(r['variant'] for r in missing)))


if __name__=='__main__':
    stats={s:verify(Path(sys.argv[1]),s) for s in EXPECTED}
    Path(sys.argv[2]).write_text(json.dumps(stats,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
    for s,r in stats.items():
        print(s,r['total'],r['valid'],r['complete'],r['partial'],r['absent'],r['missingTime'])
