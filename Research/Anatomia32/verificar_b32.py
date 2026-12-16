"""Prueba independiente del veto por desacuerdo con el contacto inicial."""
from concurrent.futures import ProcessPoolExecutor
import csv
from functools import partial
from hashlib import sha256
import json
from pathlib import Path
import sys
import time

import numpy as np
from scipy.stats import beta

from testigo32 import check,load
from seguir32 import sample
from evaluar32 import compare
from inferir32 import batch


def witness_job(row,work):
    path,r = row
    if 'estimate32' not in r:
        return None
    return check(r,sample(path),load(work/'testigo32.pt'))


def reduce_rows(rows):
    summary = {}
    for group in ['senal','ambos','senuelo','positivos']:
        g = [r for r in rows if (r['T'] is not None if group=='positivos' else r['kind']==group)]
        summary[group] = d = dict(total=len(g))
        for k in ('base','final32','testigo'):
            a = [r for r in g if r[k] is not None]
            e = [abs(r[k]-r['T']) for r in a if r['T'] is not None]
            m = 'base' if k=='base' else 'final32'
            d[k] = dict(n=len(a),hits=sum(t<.5 for t in e),mae=float(np.mean(e)) if e else None,
                        other=sum(r[m+'_t90_neighbor'] for r in a),
                        pad=sum(r[m+'_t90_pad'] for r in a),near=sum(r[m+'_t90_near'] for r in a))
    return summary


def trial(work,out):
    result = []
    for i in range(4):
        bank = f'previa{i}'
        root = work/bank
        # Requerir escritura completa antes de la inferencia, sin leer etiquetas.
        n = 1300 if i==0 else 500
        if not (root/'salida.jsonl').exists():
            for _ in range(240):
                clips = sorted((root/'clips').glob('*.mp4'))
                if len(clips)==n and all(p.stat().st_size>0 for p in clips):
                    time.sleep(2.)
                    break
                time.sleep(2.)
            else:
                raise TimeoutError(bank)
            batch(work,bank)
        records = list(map(json.loads,(root/'salida.jsonl').read_text().splitlines()))
        files = [(root/'clips'/(r['key']+'.mp4'),r) for r in records]
        with ProcessPoolExecutor(5) as p:
            evidence = list(p.map(partial(witness_job,work=work),files,chunksize=4))
        pred = {r['key']:(r,w) for r,w in zip(records,evidence,strict=True)}
        truth = list(map(json.loads,(root/'truth.jsonl').read_text().splitlines()))
        assert len(records)==len(pred)==len(truth)==n
        for r in truth:
            assert sha256((root/'clips'/(r['key']+'.mp4')).read_bytes()).hexdigest()==r['sha256']
            p,w = pred[r['key']]
            row = compare(r,p)
            row['testigo'] = row['final32'] if w and w['ok'] else None
            row['distancia'] = None if w is None else w['distance']
            row['masa'] = None if w is None else w['mass']
            result.append(row)
    assert len({r['seed'] for r in result})==2000
    assert len({r['key'] for r in result})==len({r['sha256'] for r in result})==2800
    stats = reduce_rows(result)
    print(stats)
    (out/'Testigo.json').write_text(json.dumps(stats,indent=2,allow_nan=False)+'\n')
    with (out/'Testigo.csv').open('w',encoding='utf-8-sig') as f:
        w = csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in result for k in r)))
        w.writeheader()
        w.writerows(result)


if __name__=='__main__':
    trial(*map(Path,sys.argv[1:]))
