"""Parejas con los mismos píxeles, recortes por copia de paquetes y cola blanca."""
from concurrent.futures import ProcessPoolExecutor
from collections import defaultdict
import json
import os
import time
import torch
from banco44 import ROOT,save
from comprobar40 import frame_scan,replay
from analizar44 import inspect


def recheck(row):
    torch.set_num_threads(1)
    return replay(dict(row,value=row['predictions']['44']['value']),inspect,ROOT)


def pairs(rows):
    groups = defaultdict(dict)
    for r in rows:
        groups[r['seed']][r['group']] = r
    for s in groups.values():
        for name in ('normal','retoma'):
            if name in s:
                yield s[name],s['parcial']


def compare(pair):
    a,b = pair
    t = a['start']+a['stop']+(a['delay'] if a['group']=='retoma' else 0.)
    clips = [ROOT/r['bank']/'clips'/(r['key']+'.mp4') for r in pair]
    n = frame_scan(clips,t,a['fps'])
    traces = [[v for v in r['predictions']['44']['trace'] if v[0]<=t+1.e-7] for r in pair]
    return dict(seed=a['seed'],kind=a['group'],count=n,traces=traces[0]==traces[1],
                visits=len(traces[0]),early=any(x[3] for x in traces[0]))


def run(path=ROOT/'cierres.json',dest=ROOT/'comprobacion.json',reader=recheck):
    rows = json.loads(path.read_text())
    todo = [r for r in rows if r['predictions']['44']['value']]
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','8'))) as pool:
        observed = []
        for i,a in enumerate(pool.map(reader,todo),1):
            observed.append(a)
            if i%10==0:
                print(i,len(todo),round(time.monotonic()-start,1),flush=True)
        save(dest.with_suffix('.cierres.json'),observed)
        common = list(pool.map(compare,pairs(rows)))
    report = dict(clips=len(observed),failed={k:sum(not x[k] for x in observed)
                            for k in ('matches','shortened','tail')},pairs=len(common),
                frames=sum(x['count'] for x in common),traces=sum(not x['traces'] for x in common),
                decisions=sum(x['visits'] for x in common),early=sum(x['early'] for x in common))
    print(report,flush=True)
    save(dest,report)
    assert not any(report['failed'].values()) and not report['traces']


if __name__=='__main__':
    run()
