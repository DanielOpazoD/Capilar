"""Reabrir los MP4 con las dos salvaguardas y comprobar todos sus cierres."""
from concurrent.futures import ProcessPoolExecutor
import json
import os
import time
from unittest.mock import patch
from functools import partial
import comprobar41
from comprobar40 import replay
from comprobar41 import twin
from analizarS41 import inspect
from salvaguarda41 import config,timeline,ROOT
from observar39 import save


def single(job):
    mode,row = job
    reader = partial(inspect,cfg=config(mode))
    out = replay(row,reader,ROOT)
    return dict(out,mode=mode,photo=twin(row))


if __name__=='__main__':
    original = (ROOT/'pares.json').read_bytes() if (ROOT/'pares.json').is_file() else None
    with patch('comprobar41.config',config),patch('comprobar41.timeline',timeline):
        comprobar41.check('pares')
        (ROOT/'pares.json').replace(ROOT/'paresS.json')
    if original is not None:
        (ROOT/'pares.json').write_bytes(original)
    jobs = []
    for mode in ('41S','41C'):
        rows = json.loads((ROOT/('cierres'+mode[-1]+'.json')).read_text())
        jobs.extend((mode,r) for r in rows if r['arm']==mode and r['value'])
    done = []
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.environ.get('NCPU','10'))) as pool:
        for j,row in enumerate(pool.map(single,jobs),1):
            done.append(row)
            if j%10==0:
                print(j,len(jobs),round(time.monotonic()-start,1),flush=True)
            if j==len(jobs) or jobs[j][0]!=row['mode']:
                name = 'relectura'+row['mode'][-1]
                save(ROOT/(name+'.json'),done)
                print(name,len(done),{k:sum(v[k] for v in done) for k in ('matches','shortened','tail')},flush=True)
                done = []
