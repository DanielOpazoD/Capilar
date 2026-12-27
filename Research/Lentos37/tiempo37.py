"""Costo local de lectura en archivos terminados de desarrollo. Sin entrenamiento."""
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
import numpy as np
import torch
from analizar37 import read
from analizar36 import read as previous
from referencia36 import cut
from banco37 import ROOT, spec
from evaluar37 import evaluate
from fijar37 import save


def run():
    torch.set_num_threads(1)
    clips = {}
    for r in evaluate('desarrollo'):
        if r['T']<6. or not r['label'].startswith(('t90_', 't99_')) or r['reason']:
            continue
        key = '36' if r['36'] else '37' if r['37'] else 'sin cifra'
        bucket = clips.setdefault(key, {})
        if len(bucket)<5:
            bucket.setdefault(r['group'],r)
    times = {'36':[], '37':[]}
    files = []
    with TemporaryDirectory() as folder:
        path = Path(folder)/'corte.mp4'
        for items in clips.values():
            for r in items.values():
                src = ROOT/'desarrollo/clips'/(r['key']+'.mp4')
                row = next(a for a in spec('desarrollo',r['group']) if a['key']==r['key'])
                cut(src,path,row['counts'][r['label']])
                if not files:
                    previous(path)
                    read(path)
                files.append(r['key'])
                for k in (('36','37') if len(files)%2 else ('37','36')):
                    start = perf_counter()
                    result = read(path) if k=='37' else previous(path)[0]
                    times[k].append(perf_counter()-start)
                    if r[k] is None:
                        assert 't90_s' not in result
                    else:
                        assert abs(result['t90_s']-r[k])<.001
    result = dict(n=len(files),by_result={k:len(v) for k,v in clips.items()},
                  median={k:float(np.median(t)) for k,t in times.items()})
    save(ROOT/'tiempo.json',result)
    print(result)


if __name__ == '__main__':
    run()
