"""Costo del lector local. Selección entre archivos de desarrollo, sin modificar pesos."""
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
import torch
import numpy as np
from analizar37 import read as previous
from analizar38 import read as current
from referencia36 import cut
from evaluar38 import evaluate
from fijar37 import save
from observar38 import ROOT


def run():
    buckets = {}
    for r in evaluate('ajuste'):
        if r['reason'] or r['flag']!='observable' or r['T']<=10. or not r['label'].startswith('t'):
            continue
        bucket = 'sin cifra' if not r['38'] else 'lectura'
        items = buckets.setdefault(bucket,{})
        if len(items)<8:
            items.setdefault(r['group'],r)
    costs = {'37':[],'38':[]}
    with TemporaryDirectory() as folder:
        path = Path(folder)/'corte.mp4'
        for arr in buckets.values():
            for r in arr.values():
                cut(ROOT/'ajuste/clips'/(r['key']+'.mp4'),path,r['count'])
                if not costs['37']:
                    previous(path)
                    current(path)
                for arm in (['37','38'] if len(costs['37'])%2 else ['38','37']):
                    start = perf_counter()
                    obj = current(path) if arm=='38' else previous(path)
                    costs[arm].append(perf_counter()-start)
                    if r[arm] is not None:
                        assert abs(obj['t90_s']-r[arm])<.002
                    else:
                        assert 't90_s' not in obj
    result = dict(groups={k:len(v) for k,v in buckets.items()},
                  median={k:float(np.median(v)) for k,v in costs.items()})
    save(ROOT/'tiempo.json',result)
    print(result)


if __name__=='__main__':
    torch.set_num_threads(1)
    run()
