"""Último banco rápido. Se reabre la política adicional ante recortes y sustituciones."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
import os
import time
import torch
from serieS44 import BANK
from banco44 import ROOT,save
from banco43 import decode,initial_frame
from comparar44 import prior
from espacial44 import identity
from examen44 import check,evaluate,score,metrics,HERE
from politica44 import config,timeline as dynamic
from seguridad44 import timeline,inspect,config as fixed
from estable44 import read
from consistencia44 import gates
from fija44 import infer
from comprobar44 import run
from comprobar40 import replay


def one(r):
    torch.set_num_threads(1)
    file = ROOT/BANK/'clips'/(r['key']+'.mp4')
    assert sha256(file.read_bytes()).hexdigest()==r['sha256']
    t,im,raw = decode(file)
    z = read(t,im,raw,initial_frame(file))
    observations,rest = infer(z,t[-1]),gates(z,t[-1])
    seq = prior(BANK,r)
    p = r['predictions']
    p['44C'] = score(r,dynamic(seq,observations,rest,fixed()))
    p['44S'] = score(r,timeline(seq,observations,rest,fixed()))
    if p['44S']['value']:
        r['identidadS'] = identity(r,p['44S']['value'])
    return r


def recheck(r):
    return replay(dict(r,value=r['predictions']['44']['value']),inspect,ROOT)


if __name__=='__main__':
    check()
    for line in (HERE/'codigoS44.sha256').read_text().splitlines():
        digest,path = line.split()
        assert sha256((HERE/path).read_bytes()).hexdigest()==digest
    start = time.monotonic()
    while len(list((ROOT/BANK/'reposo').glob('*.json')))<360:
        if time.monotonic()-start>1300:
            raise TimeoutError(BANK)
        time.sleep(3)
    assert config()['weights']==json.loads((ROOT/BANK/'ventanas/pesos.json').read_text())
    rows = list(evaluate(BANK,config()))
    assert len(rows)==360 and len({r['seed'] for r in rows})==120
    assert set(r['seed'] for r in rows)==set(range(1448001,1448121))
    with ProcessPoolExecutor(int(os.getenv('NCPU','8'))) as pool:
        out = list(pool.map(one,rows))
    save(ROOT/'seguridad.json',out)
    for m in ('41C','43','44','44C','44S'):
        a = metrics(out,m)
        b = metrics(out,m,4.5)
        print(m,*(a[k] for k in ('accepted','hits','mae','large','fp','early')),b['accepted'],b['hits'],flush=True)
    selected = [dict(r,predictions={'44':r['predictions']['44S']}) for r in out]
    save(ROOT/'relecturaS.json',selected)
    run(ROOT/'relecturaS.json',ROOT/'comprobacionS.json',recheck)
