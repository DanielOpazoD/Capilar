"""Regresión en el examen ya conocido de 36, sin modificar pesos ni umbrales."""
import json
import time
import numpy as np
import torch

from banco36 import rows
from observar36 import ROOT as OLD, decode, observe
from politica36 import load, decision
from banco37 import ROOT
from politica37 import filter_base, policy
from inferir37 import initial_frame, batch, stability


def run():
    policy()
    start = time.monotonic()
    it = iter(map(json.loads, (OLD/'examen.jsonl').read_text().splitlines()))
    cache, ref = None, None
    path = ROOT/'historico-senales.jsonl'
    def flush(items,f):
        xs = [x for _,_,x in items if x is not None]
        more = iter(batch(np.stack(xs)) if xs else [])
        for r,q,x in items:
            z = next(more) if x is not None else {}
            print(json.dumps(dict(row=r,q=q,z=z),allow_nan=False), file=f)
        items.clear()
    jobs = []
    with path.with_suffix('.part').open('w') as f:
        for i,(r,x) in enumerate(rows('examen', True)):
            q = dict(reason=r['reason'])
            if not r['reason']:
                item = next(it)
                assert (item['key'],item['label']) == (r['key'],r['label'])
                q = item['values']
            base = decision(q,load())
            if 'final' not in base and not filter_base(q,base):
                if r['key'] != cache:
                    file = OLD/'examen/clips'/(r['key']+'.mp4')
                    t,im,precise = decode(file)
                    ref = initial_frame(file)
                    cache = r['key']
                # La observación de 36 se guardó sin coordenadas de contacto.
                n = r['count']
                meta, actual = observe(t[:n], im[:n], precise[:n])
                assert not meta['reason']
                np.testing.assert_allclose(actual,x,atol=1.e-5,rtol=0.)
                q.update(stability(x,meta,ref))
            else:
                x = None
            if r['label'].startswith('t99_'):
                r['label'] = r['label'].removesuffix('.0')
            jobs.append((r,q,x))
            if len(jobs) >= 320:
                flush(jobs, f)
                print(i+1,round(time.monotonic()-start,1),flush=True)
        flush(jobs, f)
    assert next(it,None) is None
    path.with_suffix('.part').replace(path)


if __name__ == '__main__':
    torch.set_num_threads(1)
    run()
