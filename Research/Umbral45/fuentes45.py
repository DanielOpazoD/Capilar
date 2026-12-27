"""Material anterior de desarrollo. No se abren aquí los dos exámenes nuevos."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import json
import os
import time
import torch
from banco45 import ROOT,save_track,load_track,read,decode,initial_frame,save
from banco44 import ROOT as PREV
from banco43 import ROOT as OLD
from comparar44 import prior

SOURCES = {'curso':OLD/'escuela','inicial':OLD/'examen','repeticion':OLD/'replica43/examen',
    'segundo':OLD/'confirmacion43/examen','desarrollo':PREV/'mixto','calibracion':PREV/'mixto2',
    'breves':PREV/'breves'}
TRAIN = ('curso','inicial','repeticion','segundo')


def clips(label):
    folder = SOURCES[label]
    for path in sorted((folder/'manos').glob('*.json')):
        for r in json.loads(path.read_text()):
            yield label,r


def target(label,r):
    folder = SOURCES[label] if label in ('desarrollo','breves') else ROOT/label
    return folder/'estable'/(r['key']+'.npz')


def track(label,r):
    return load_track(target(label,r))


def cached(item):
    label,r = item
    out = target(label,r)
    if not out.exists():
        torch.set_num_threads(1)
        file = SOURCES[label]/'clips'/(r['key']+'.mp4')
        assert sha256(file.read_bytes()).hexdigest()==r['sha256']
        save_track(out,read(*decode(file),initial_frame(file)))


def previous(label,r):
    if label not in ('desarrollo','calibracion','breves'):
        raise ValueError(label)
    return prior(SOURCES[label].name,r)


if __name__=='__main__':
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','6'))) as pool:
        for label in (*TRAIN,'calibracion'):
            (ROOT/label/'estable').mkdir(parents=True,exist_ok=True)
            all_items = list(clips(label))
            for i,_ in enumerate(pool.map(cached,all_items),1):
                if i%100==0 or i==len(all_items):
                    print(label,i,len(all_items),round(time.monotonic()-start,1),flush=True)
