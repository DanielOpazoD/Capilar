"""Réplica independiente con el mismo diseño y otras semillas. Ningún reentrenamiento."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from unittest.mock import patch
import json
import os
import time
import torch
import banco44
from banco44 import ROOT,Independent,save,design
from banco43 import decode,initial_frame
from comparar44 import cached
from estable44 import read
from ventanas44 import packet,windows,hashes
from consistencia44 import gates

SETS = {'breves2':range(1445001,1445181),'mixto2':range(1446001,1446181)}


def prepare(pair):
    name,seed = pair
    torch.set_num_threads(1)
    base = ROOT/name
    specs = base/'manos'/f'{seed}.json'
    with patch.dict(banco44.IDS,{name[:-1]:SETS[name]}):
        items = list(design(name[:-1],seed))
    if not specs.exists():
        scene = Independent(items[0])
        save(specs,[scene.render(r,base/'clips') for r in items])
    for r in json.loads(specs.read_text()):
        key = r['key']
        paths = [base/k/(key+'.json') for k in ('lectores','ventanas','reposo')]
        if all(f.exists() for f in paths):
            continue
        file = base/'clips'/(key+'.mp4')
        assert sha256(file.read_bytes()).hexdigest()==r['sha256']
        t,im,raw = decode(file)
        rest = initial_frame(file)
        z = read(t,im,raw,rest)
        save(paths[0],cached(t,im,raw,rest))
        save(paths[1],windows(packet(z),t[-1]))
        save(paths[2],gates(z,t[-1]))


if __name__=='__main__':
    todo = []
    for name in SETS:
        for k in ('lectores','ventanas','reposo','manos','clips'):
            (ROOT/name/k).mkdir(exist_ok=True,parents=True)
        f = ROOT/name/'ventanas'/'pesos.json'
        if not f.exists():
            save(f,hashes())
        assert hashes()==json.loads(f.read_text())
        todo.extend((name,s) for s in SETS[name])
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','12'))) as pool:
        for i,_ in enumerate(pool.map(prepare,todo),1):
            if i%12==0:
                print(i,len(todo),round(time.monotonic()-start,1),flush=True)
