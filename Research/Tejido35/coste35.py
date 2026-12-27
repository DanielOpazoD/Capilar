"""Coste local tras calentar los lectores. Diez archivos ya admitidos en desarrollo."""
import time
import numpy as np
import torch
from analizar34 import read as before
from analizar35 import read
from decidir35 import load
from laboratorio35 import ROOT,gather,save
from evaluar35 import apply


def run():
    rows=apply(gather('elige'),load())
    chosen=[r for r in rows if not r['rep'] and 'final' in r][:11]
    values={'34':[],'35':[]}
    for j,r in enumerate(chosen):
        path=ROOT/'elige/clips'/(r['key']+'.mp4')
        for k in (['35','34'] if j%2 else ['34','35']):
            start=time.perf_counter()
            result,_=before(path,rescue=True,contrast=True) if k=='34' else read(path)
            dt=time.perf_counter()-start
            if k=='34':
                assert abs(result['comparacion']['estable_s']-r['stable'])<.0002
            else:
                assert abs(result['t90_s']-r['final'])<.0002
            if j:
                values[k].append(dt)
    out={k:dict(seconds=v,median=float(np.median(v))) for k,v in values.items()}
    save(ROOT/'coste.json',out)
    print('Medianas',out['34']['median'],out['35']['median'])


if __name__=='__main__':
    torch.set_num_threads(2)
    run()
