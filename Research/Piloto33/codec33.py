"""Repetir el mismo render y la misma semilla cambiando únicamente el CRF de H.264."""
import json
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import numpy as np
from simular33 import ROOT,Scene,design,BANK
from extraer33 import batch
from series33 import pack,freeze_baseline


def render(seed):
    r=next(design(seed,'confirma'))
    assert r['kind']=='base'
    r.update(key=sha256(f'codec/{seed}'.encode()).hexdigest()[:22],
             crf=r['crf']+6 if r['crf']<=21 else r['crf']-6)
    return Scene(r).render(r,ROOT/'codec'/'clips')


def create():
    dest=ROOT/'codec'
    (dest/'clips').mkdir(parents=True,exist_ok=True)
    first,n=BANK['confirma']
    if not (dest/'truth.jsonl').exists():
        with ProcessPoolExecutor(3) as pool:
            rows=list(pool.map(render,range(first,first+n)))
        (dest/'truth.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in rows))
    batch('codec',3)
    pack('codec')
    freeze_baseline('codec')


if __name__=='__main__':
    create()
