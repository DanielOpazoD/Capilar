"""Las 48 variantes pertenecen a una sola mano conocida. No se suman al examen nuevo."""
from concurrent.futures import ProcessPoolExecutor
from itertools import product
import json
import sys
import os
import torch
from banco42 import ROOT,observations,initial_frame,decode,save
from salvaguarda41 import timeline as old,config
from contraste42 import selective

OLD = ROOT.parent/'r41'
SCENES = list(product((1,0),(1,0),(1,0),(1,0),range(3)))


def record(job):
    torch.set_num_threads(1)
    key = ''.join(map(str,job))
    path = OLD/'diagnostico'/'clips'/(key+'.mp4')
    target = ROOT/'variantes'/(key+'.json')
    if not target.is_file():
        save(target,list(observations(*decode(path),initial_frame(path))))


def test(reader):
    cfg = config('41C')
    previous = config('41S')
    checks = []
    for job in SCENES:
        key = ''.join(map(str,job))
        scene = json.loads((OLD/'diagnostico'/(key+'.json')).read_text())
        seq = json.loads((ROOT/'variantes'/(key+'.json')).read_text())
        a,b = (list(fn(seq,cfg))[-1]['event'] for fn in (old,reader))
        prior = list(old(seq,previous))[-1]['event']
        assert (prior['at'] if prior else None)==scene['issue']
        checks.append(dict(case=key,prior=scene['issue'],original=a['at'] if a else None,after=b['at'] if b else None))
    assert sum(bool(r['prior']) for r in checks)==12
    return checks


if __name__=='__main__':
    (ROOT/'variantes').mkdir(exist_ok=True)
    if '--preparar' in sys.argv:
        with ProcessPoolExecutor(int(os.getenv('NCPU','8'))) as pool:
            list(pool.map(record,SCENES))
        fn = selective
        target = 'variantes-selectiva'
    else:
        from politica42 import timeline as fn
        target = 'variantes-final'
    checks = test(fn)
    print({k:sum(bool(r[k]) for r in checks) for k in ('prior','original','after')})
    save(ROOT/(target+'.json'),checks)
