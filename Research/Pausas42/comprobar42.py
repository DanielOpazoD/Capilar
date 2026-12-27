"""Reabrir desde los MP4 y ensayar eliminación y reemplazo de la cola."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json
import os
from comprobar40 import replay
from analizarS41 import observations
from observar39 import save
from banco42 import ROOT
from salvaguarda41 import config,timeline as old
from politica42 import timeline


def inspect(t,im,precise,rest):
    return list(timeline(observations(t,im,precise,rest),config('41C')))


def original(t,im,precise,rest):
    return list(old(observations(t,im,precise,rest),config('41C')))


def run(job):
    k,row = job
    reader = inspect if k=='42' else original
    return dict(replay(row,reader,ROOT),arm=k)


if __name__=='__main__':
    jobs = []
    cfg = config('41C')
    for r in json.loads((ROOT/'lecturas.json').read_text()):
        seq = json.loads((ROOT/'observaciones'/(r['key']+'.json')).read_text())
        for arm,reader in [('42',timeline),('41C',old)]:
            if arm=='41C' and r['41C']['at']==r['42']['at']:
                continue
            event = list(reader(seq,cfg))[-1]['event']
            if event:
                assert event['t90']==r[arm]['time'] and event['at']==r[arm]['at']
                jobs.append((arm,dict(key=r['key'],value=event,bank='')))
    with ProcessPoolExecutor(int(os.getenv('NCPU','8'))) as pool:
        out = list(pool.map(run,jobs))
    save(ROOT/'recortes.json',out)
    print('Total',len(out),'42',sum(r['arm']=='42' for r in out),
          {k:sum(v[k] for v in out) for k in ('matches','shortened','tail')})
    assert all(r[k] for r in out for k in ('matches','shortened','tail'))
