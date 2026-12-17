"""Análisis en segundos de video prefijados. No elegir instantes con las etiquetas."""
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from trayectoria46 import paths
from preparar46 import source,examples
from entrenar46 import trainable
from banco46 import ROOT,curve

def sample(job):
    r,b = job
    row,s,_ = source(r['key'])
    a = paths(s,range(7,40))
    records = []
    for at,x in a.items():
        age = at-s['m']['onset']
        t = at-r['start']
        delta = t-(r['T'] or (r['stop']+r['ramp']))
        v = r['group']!='control'
        # La etiqueta de detención auxiliar carece de T90. No se cuenta como cruce.
        y = [age,delta,curve(t,r) if v else .5,r['group']=='retoma',v,
             r['T'] is not None and delta>=0.,r['group']=='normal',trainable(dict(r,bank=b))]
        records.append((x,y,r['key'],at,r['seed']))
    return records

if __name__=='__main__':
    with ProcessPoolExecutor(9) as pool:
        samples = [s for a in pool.map(sample,examples(),chunksize=9) for s in a]
    x,y,k,t,g = map(np.asarray,zip(*samples,strict=True))
    assert np.isfinite(x).all()
    np.savez(ROOT/'formas.npz',x=x,y=y,k=k,t=t,g=g)
    print(x.shape,y.shape)
