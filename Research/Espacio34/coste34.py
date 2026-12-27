"""Cronometraje exploratorio alternado sobre diez MP4 aceptados de selección."""
import time
import numpy as np
import torch
from analizar33 import analyze
from analizar34 import read
from datos34 import ROOT,save
from rejilla34 import source


def test():
    with np.load(ROOT/'referencia/seleccion.npz') as f:
        keys=f['keys'][f['admit']][:11]
    runs={'33':lambda path:analyze(path,allow_rescue=True),
          '34':lambda path:read(path,rescue=True)[0]}
    elapsed={k:[] for k in runs}
    for i,key in enumerate(keys):
        path=source('seleccion')/'clips'/(key+'.mp4')
        for k in (list(runs) if i%2 else list(runs)[::-1]):
            begin=time.perf_counter()
            out=runs[k](path)
            dt=time.perf_counter()-begin
            assert out.get('t90_s')
            if i:
                elapsed[k].append(dt)
    data={k:dict(seconds=v,median=float(np.median(v))) for k,v in elapsed.items()}
    save(ROOT/'coste.json',data)
    print({k:v['median'] for k,v in data.items()})


if __name__=='__main__':
    torch.set_num_threads(2)
    test()
