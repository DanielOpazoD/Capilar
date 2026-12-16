"""Producir predicciones en lote. Solo hay acceso a las rejillas del prefijo actual."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from unittest.mock import patch
import json
import sys
import os
import time
import numpy as np
import torch
from red41 import ROOT,prepared,optics,color,SEEDS,hashes
from banco40 import ROOT as OLD
from observar39 import save
from referencia41 import DEV,CAL,TEST


def getbase(name):
    if name in TEST:
        return ROOT/name
    if name in DEV or name in CAL:
        return OLD/name
    raise ValueError(name)


def prepare(job):
    name,chunk = job
    folder = ROOT/'optica'/name
    batch = folder/(chunk[0].stem+'.npz')
    if batch.is_file():
        return
    parts = []
    lengths = []
    for f in chunk:
        with np.load(f,allow_pickle=False) as data:
            a = data['x']
            lengths.append(len(a))
            if len(a):
                parts.append(a)
    x = np.concatenate(parts) if parts else np.zeros((0,176,265),'f')
    with batch.with_suffix('.part').open('wb') as file:
        np.savez(file,keys=[f.stem for f in chunk],count=lengths,mask=x[:,:,-1],
                 z=optics(x) if len(x) else np.zeros((0,176,80),'f'),signal=color(x))
    batch.with_suffix('.part').replace(batch)


def features(names):
    jobs = []
    for name in names:
        assert len(list((getbase(name)/'vistas').glob('*.npz')))==dict(examen=400,dificil=240,
            pares=64,replica=240,estres=96,gemelos=32,nuevo=360,limite=120,pausa=48)[name]
        (ROOT/'optica'/name).mkdir(exist_ok=True,parents=True)
        paths = sorted((getbase(name)/'vistas').glob('*.npz'))
        for i in range(0,len(paths),5):
            jobs.append((name,paths[i:i+5]))
    with ProcessPoolExecutor(int(os.getenv('NCPU','2'))) as pool:
        list(pool.map(prepare,jobs))


def infer(names,trial=False):
    torch.set_num_threads(1)
    dest = ROOT/'prueba' if trial else ROOT
    seeds = SEEDS[:2] if trial else SEEDS
    for name in names:
        if trial and name not in DEV:
            raise ValueError('El piloto solo puede ver desarrollo')
        files = sorted((ROOT/'optica'/name).glob('*.npz'))
        folder = dest/'salidas'/name
        folder.mkdir(exist_ok=True,parents=True)
        digest = folder.parent/'red.json'
        if not trial:
            if digest.exists() and hashes()!=json.loads(digest.read_text()):
                raise ValueError('Predicciones de otro modelo')
            save(digest,hashes())
        started = time.monotonic()
        count = 0
        for p in files:
            with np.load(p,allow_pickle=False) as z:
                keys = z['keys']
                count += len(keys)
                if all((folder/(k+'.json')).exists() for k in keys):
                    continue
                with patch('red41.ROOT',dest):
                    results = prepared(z['z'],z['mask'],z['signal'],seeds) if len(z['mask']) else []
                j = 0
                for k,n in zip(keys,z['count'],strict=True):
                    save(folder/(k+'.json'),results[j:j+n])
                    j += int(n)
                assert j==len(results)
        assert count==len(list((getbase(name)/'vistas').glob('*.npz')))
        print(name,count,round(time.monotonic()-started,2),flush=True)


if __name__=='__main__':
    mode,*names = sys.argv[1:]
    if mode=='preparar':
        features(names)
    elif mode in ('inferir','piloto'):
        infer(names,mode=='piloto')
    else:
        raise ValueError(mode)
