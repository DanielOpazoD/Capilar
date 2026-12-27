"""Las observaciones del modelo no contienen la semilla, la etiqueta ni la duración real."""
from hashlib import sha256
from pathlib import Path
import json
import os
import sys
import time
import numpy as np
import torch
from banco40 import ROOT
from perfil40 import check_rest,photometry
from red40 import SEEDS,infer
from observar39 import save


def hashes():
    return {str(seed):sha256((ROOT/'pesos'/f'estado-{seed}.pt').read_bytes()).hexdigest()
            for seed in SEEDS}


def observation(row,x,rest,net=None):
    m = row['meta']
    if x is None:
        return dict(m=m)
    photo = photometry(x)
    if photo is None:
        return dict(m=m)
    if net is None:
        net = infer(x[None])[0]
    q = row['q']
    # Lista cerrada de entradas posretirada. 38c se usa solo como comparador en la evaluación.
    keys = ('time','history','old','std','passed','crossed','glare','glareBody','witness','signal',
            'future','steady','plateau','spread','historySpread','debt','tissue','colorBody')
    basic = {k:q[k] for k in keys}
    more = row.get('extra',{})
    names = ('fraction','compact','f56','phase_history','phase_conf','phase_last','phase_std',
             'frac_sd','frac_future','gap_spatial','direct','adjusted','delta','phase','phase_debt')
    scales = {k:more[k] for k in names} if more else {}
    return dict(m=m,light=photo,net=net,q=basic,other=scales,rest=check_rest(x,m,rest))


def process(folder):
    pending,grids = [],[]
    def flush():
        if not pending:
            return
        predictions = iter(infer(np.stack(grids)) if grids else [])
        for dest,items,rest in pending:
            obs = [observation(row,x,rest,next(predictions) if x is not None else None) for row,x in items]
            save(dest,obs)
        assert next(predictions,None) is None
        pending.clear()
        grids.clear()
    for p in sorted((folder/'vistas').glob('*.npz')):
        dest = folder/'modelo'/(p.stem+'.json')
        if dest.exists():
            continue
        with np.load(p,allow_pickle=False) as f:
            hist = json.loads(str(f['history']))
            x = f['x']
            grid = iter(x)
            pairs = [(row,next(grid) if not row['meta']['reason'] else None) for row in hist]
            assert next(grid,None) is None
            pending.append((dest,pairs,f['rest']))
            grids.extend(x)
        if len(grids)>=48 or len(pending)>=40:
            flush()
    flush()


def run(names):
    torch.set_num_threads(1)
    for name in names:
        folder = ROOT/name
        (folder/'modelo').mkdir(exist_ok=True,parents=True)
        digest = folder/'red.json'
        if digest.exists():
            if json.loads(digest.read_text())!=hashes():
                raise ValueError('Las señales guardadas corresponden a otros pesos')
        else:
            save(digest,hashes())
        start = time.monotonic()
        process(folder)
        print(name,len(list((folder/'modelo').glob('*.json'))),round(time.monotonic()-start,1),flush=True)


if __name__=='__main__':
    run(sys.argv[1:])
