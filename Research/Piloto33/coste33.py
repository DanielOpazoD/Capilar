"""Latencia de un archivo, alternando el orden y separando el calentamiento."""
from time import perf_counter
import platform
import torch
import numpy as np
from datos33 import ROOT,source,save
from evaluar33 import run
from decidir33 import load
import analizar32,analizar33


def measure():
    torch.set_num_threads(2)
    rows=[r for r in run('elige',load()) if r['T'] and r['keep'] and not r['rep']]
    samples=[r for w in [108,240] for r in [a for a in rows if a['w']==w][:5]]
    def bench(r,idx):
        path=source('elige')/'clips'/(r['key']+'.mp4')
        result={}
        names=['previo','mezcla']
        for name in (names if idx%2 else names[::-1]):
            func=analizar32.analyze if name=='previo' else analizar33.analyze
            start=perf_counter()
            y=func(path)
            result[name]=perf_counter()-start
            if y['t90_s'] is None or abs(r[name]-y['t90_s'])>.0001:
                raise ValueError('Diferencia entre lector y lote')
        return dict(width=r['w'],**result)
    bench(samples[0],0)
    data=[bench(r,i) for i,r in enumerate(samples)]
    out={k:float(np.median([z[k] for z in data])) for k in ['previo','mezcla']}
    save(ROOT/'coste.json',dict(samples=data,median=out,threads=2,arch=platform.machine(),
                               torch=str(torch.__version__),numpy=str(np.__version__)))
    print(out,flush=True)


if __name__=='__main__':
    measure()
