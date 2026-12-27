"""Prueba de desarrollo adicional con las manos de ajuste de 37, ajenas al examen."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
import os
import numpy as np
import torch
from banco37 import ROOT as PREV
from observar39 import ROOT,save,snapshots
from prefijos39 import recorded


def old():
    for b in ('desarrollo','mesetaDev'):
        for p in sorted((PREV/b).glob('*.npz')):
            with np.load(p) as f:
                for r in json.loads(str(f['scenes'])):
                    if r['T'] and r['T']>10.:
                        continue
                    yield b,dict(r,rest=r.get('t99'))


def worker(job):
    torch.set_num_threads(1)
    b,r = job
    dest = ROOT/'anterior'/(r['key']+'.json')
    if dest.exists():
        return
    path = PREV/b/'clips'/(r['key']+'.mp4')
    assert sha256(path.read_bytes()).hexdigest()==r['sha256']
    rest,stream = recorded(path)
    entries = snapshots([(dict(m,tick=t),x,rest) for t,m,x in stream])
    save(dest,entries)


def data():
    for _,r in old():
        yield r,json.loads((ROOT/'anterior'/(r['key']+'.json')).read_text())


if __name__=='__main__':
    (ROOT/'anterior').mkdir(exist_ok=True)
    with ProcessPoolExecutor(int(os.getenv('NCPU','4'))) as pool:
        items = list(old())
        for i,_ in enumerate(pool.map(worker,items),1):
            if i%25==0 or i==len(items):
                print(i,len(items),flush=True)
