"""Intervención independiente para bandas de color. Cambiar solo el reflejo tardío."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from unittest.mock import patch
from hashlib import sha256
import json,os,time
import numpy as np
import torch
from banco47 import ROOT,Pair,save,frame_scan,decode,initial_frame,read,save_track
import reflejos47 as light

TRIAL = ROOT/'intervencion'
IDS = range(1473001,1473097)

class Pulse(Pair):
    def light(self,r,t,w):
        loc,xx,yy,v,trail = super().light(r,t,w)
        # Intervenir solo después del corte conocido para la auditoría.
        age = np.maximum(0.,t-r['switch'])
        flare = np.minimum(age/1.5,1.)**2*np.exp(-np.maximum(age-1.5,0.)/4.)
        v = v*.10+r['extra']*flare
        return loc,xx,yy,v.astype('f'),trail

def treatments(seed):
    with patch.object(light,'IDS',IDS):
        pair = list(light.cases(seed))
    j = int(np.random.default_rng(478917).permutation(len(IDS))[seed-IDS.start])
    v = next(r for r in pair if (r['T'] is not None)==(j%2==0))
    rng = np.random.default_rng([seed,47301])
    onset = float(rng.uniform(6.,15.))
    amplitude = float(rng.uniform(.14,.44))
    for a in (0.,amplitude):
        yield dict(v,switch=onset,extra=a,noise=471100000+seed,
                   key=sha256(f'intervencion-{seed}-{a}'.encode()).hexdigest()[:24])

def job(seed):
    torch.set_num_threads(1)
    dest = TRIAL/f'{seed}.json'
    if dest.exists():
        return
    videos = list(treatments(seed))
    scene = Pulse(videos[0])
    records = [scene.render(r,TRIAL/'clips') for r in videos]
    r = videos[0]
    files = [TRIAL/'clips'/(v['key']+'.mp4') for v in videos]
    count = frame_scan(files,r['start']+r['switch'],r['fps'])
    for movie,v in zip(files,videos,strict=True):
        t,im,raw = decode(movie)
        z = read(t,im,raw,initial_frame(movie))
        save_track(TRIAL/(v['key']+'.npz'),z)
    save(dest,dict(records=records,count=count))

if __name__=='__main__':
    (TRIAL/'clips').mkdir(exist_ok=True,parents=True)
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','7'))) as pool:
        for i,_ in enumerate(pool.map(job,IDS),1):
            if i%12==0:
                print(i,round(time.monotonic()-start,1),flush=True)
