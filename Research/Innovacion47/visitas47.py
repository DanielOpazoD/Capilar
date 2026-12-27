"""Información disponible en cada visita, sin guardas de reposo para el reloj."""
from concurrent.futures import ProcessPoolExecutor
import os,json,torch
import numpy as np
from banco47 import ROOT,save
from datos47 import OLD44,OLD45,prior
from banco45 import load_track
from entradas45 import convert,extract
from politica45 import observations
from desarrollo47 import history

def job(pack):
    torch.set_num_threads(1)
    folder,r,version = pack
    k = r['key']
    seq = convert(json.loads((folder/'lectores'/(k+'.json')).read_text()))
    z = load_track(folder/'estable'/(k+'.npz'))
    if z is None:
        return
    if version==44:
        inp = extract(seq,z,40.-1/r['fps'])
    else:
        inp = json.loads((folder/'entradas'/(k+'.json')).read_text())
    vv = history(observations(seq,inp),z)
    return dict(key=k,views=vv,m=z['m'],start=r['start'],T=r['T'],group=r['group'],seed=r['seed'])

if __name__=='__main__':
    jobs = [a for a in prior() if a[2]==45 or a[0].name=='mixto']
    with ProcessPoolExecutor(5) as pool:
        records = [h for h in pool.map(job,jobs,chunksize=8) if h]
    save(ROOT/'visitas.json',records)
    print(len(records),sum(len(h['views']) for h in records))
