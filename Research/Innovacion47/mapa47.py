"""Cruzar el cambio del tejido y un reflejo local, conservando movimiento y cámara."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from unittest.mock import patch
from pathlib import Path
import json,os,time
import numpy as np
import torch
from banco47 import ROOT,BANK,design,Pair,curve,save,save_track,decode,read,initial_frame
from analizar47 import measure

MAP = ROOT/'mapa'
HANDS = range(1475001,1475097)
RANGES = ((1.1,2.),(2.,3.),(3.,4.),(4.,5.),(5.,6.),(6.,8.))

def trials(seed):
    with patch.dict(BANK,brusca=HANDS):
        r = next(design('brusca',seed))
    # Los dos bloques se equilibran por separado.
    i = seed-HANDS.start
    j = np.random.default_rng(473983+i//48).permutation(48)[i%48]
    rng = np.random.default_rng([seed,47919])
    t = float(rng.uniform(*RANGES[j%6]))
    fps = int(rng.choice([20,24,30]))
    r.update(width=int(rng.choice([108,144])),fps=fps,start=round(r['start']*fps)/fps,
             length=10.+1./fps,duration=t,alt=bool(rng.uniform()<.25),noise=475000000+seed,
             peak=float(rng.uniform(1.3,6.5)),light_seconds=float(rng.uniform(.55,3.5)),
             tint=rng.uniform(.87,1.13,3).tolist(),band=int(j%6),spot=0.,ramp=0.)
    strength = float(rng.uniform(.12,.44))
    for tissue in (False,True):
        for spec in (False,True):
            u = dict(r,group='normal' if tissue else 'control',T=t if tissue else None,spec=spec,
                     sweep=strength if spec else 0.,
                     key=sha256(f'mapa-{seed}-{tissue}-{spec}'.encode()).hexdigest()[:24])
            assert not tissue or abs(curve(t,u)-.1)<1.e-6
            yield u

def run(seed):
    torch.set_num_threads(1)
    path = MAP/f'{seed}.json'
    if path.exists():
        return
    items = list(trials(seed))
    scene = Pair(items[0])
    rows = []
    for item in items:
        r = scene.render(item,MAP/'clips')
        p = MAP/'clips'/(r['key']+'.mp4')
        rest = initial_frame(p)
        t,im,raw = decode(p)
        assert abs(t[-1]-r['start']-10.)<1.e-4
        store = read(t,im,raw,rest)
        save_track(MAP/(r['key']+'.npz'),store)
        # El corte etiquetado define la duración disponible, nunca entra en el lector.
        r['cuts'] = {}
        for limit in (8,10):
            n = len(t)-(10-limit)*r['fps']
            events,trace,_ = measure(t[:n],im[:n],raw[:n],rest)
            r['cuts'][str(limit)] = {k:events[k] for k in ('46','47')}
        rows.append(r)
    save(path,rows)

if __name__=='__main__':
    (MAP/'clips').mkdir(exist_ok=True,parents=True)
    start = time.monotonic()
    stamp = MAP/'sello'
    digest = sha256(Path(__file__).read_bytes()).hexdigest()
    if not stamp.exists():
        stamp.write_text(digest)
    assert stamp.read_text()==digest
    with ProcessPoolExecutor(int(os.getenv('NCPU','10'))) as pool:
        for i,_ in enumerate(pool.map(run,HANDS),1):
            if i%8==0:
                print(i,round(time.monotonic()-start,1),flush=True)
