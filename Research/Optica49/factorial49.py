"""Completar, después del examen, el contraste reflejo × cámara × compresión."""
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch
from hashlib import sha256
from collections import defaultdict
import os,json,time
import numpy as np
from base49 import ROOT,OUT,HERE,SENSOR,records
from examen49 import read,sealed
import compresion49 as rig
from resumen49 import overview,paired

EXTRA = ROOT/'factorial'
FOUR = ('base','brillo','camara','ambos')

def work(seed):
    with patch.multiple(rig,HIGH=EXTRA,SCENES=FOUR[:2]):
        rig.work(seed)

def load():
    rows = [r for r in read('sensor') if r['variant'] in FOUR]
    more = [r for _,r in records(((rig.HIGH,SENSOR[1]),(EXTRA,SENSOR[1]))) if r['variant'] in FOUR]
    assert len(rows)==len(more)==768
    groups = defaultdict(dict)
    for k,bank in [('original',rows),('detalle',more)]:
        for r in bank:
            groups[r['seed']][k,r['variant']] = r
    assert len(groups)==192
    assert all(len(g)==8 and len({r['T'] for r in g.values()})==1 for g in groups.values())
    return rows,more,groups

def report():
    a,b,g = load()
    result = {}
    for key,bank in [('original',a),('detalle',b)]:
        result[key] = dict(summary={k:overview([r for r in bank if r['variant']==k],('48T','49')) for k in FOUR},
                  pairs=paired(bank),replayed=sum(bool(r['checked']) for r in bank))
    # Por mano, efecto de conservar detalle en cada uno de los cuatro escenarios.
    # Diferencia triple de recuentos. Mantener los 192 denominadores completos.
    for metric in ('hit','ok','fp'):
        data = np.array([[int(h['detalle',v]['predictions']['49'][metric])-
             int(h['original',v]['predictions']['49'][metric]) for v in FOUR] for h in g.values()])
        v = data@np.array([1,-1,-1,1])
        draw = np.random.default_rng(4904).choice(v,(5000,len(v))).sum(1)
        result[metric] = dict(delta=data.sum(0).tolist(),order=FOUR,
             interaction=int(v.sum()),ci=np.percentile(draw,[2.5,97.5]).tolist())
    for folder in (OUT,HERE/'datos'):
        (folder/'Factorial49.json').write_text(json.dumps(result,ensure_ascii=False,allow_nan=False,indent=1)+'\n')
    print(result['hit'])
    for v in FOUR:
        print(v,[(s['49']['ok'],s['49']['hits'],s['49']['fp']) for s in
              (result[k]['summary'][v] for k in ('original','detalle'))])

if __name__=='__main__':
    sealed()
    (EXTRA/'clips').mkdir(exist_ok=True,parents=True)
    tag = EXTRA/'sello'
    h = sha256((HERE/'factorial49.py').read_bytes()).hexdigest()
    if not tag.exists():
        tag.write_text(h)
    assert tag.read_text()==h
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','9'))) as pool:
        for i,_ in enumerate(pool.map(work,SENSOR[1]),1):
            if i%24==0:
                print(i,round(time.monotonic()-start,1),flush=True)
    report()
