"""Experimento diagnóstico de Fable. Las referencias imposibles NO entran en el lector."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from unittest.mock import patch
import json,os,time
import numpy as np
import torch
from banco46 import ROOT,Pair,SERIES,trials,decode,read,initial_frame,save
from simular33 import motion
from extraer33 import read_patch
from optica45 import channels
from residuo45 import reference,residual
from consenso45 import tint

SOURCE = range(1464001,1464193)
DEST = ROOT/'anclas'

class Counterfactual(Pair):
    def profile(self,t,r):
        if r['group']=='origen':
            return np.ones_like(t)
        if r['group']=='reposo':
            return np.zeros_like(t)
        return super().profile(t,r)

def tape(scene,r,j):
    u = dict(r,noise=461000000+4*r['seed']+j,key=sha256(f"ancla/{r['seed']}/{j}".encode()).hexdigest()[:24])
    meta = scene.render(u,DEST/'clips')
    path = DEST/'clips'/(meta['key']+'.mp4')
    t,im,raw = decode(path)
    return meta,t,im,raw,path

def ratio(a,b,c):
    # Mismo estimador 45E sustituyendo solo el nivel inicial y el de reposo.
    rel = np.median(channels(c[:,:86]),0)
    origin = np.median(channels(a[:,:86]),0)-rel
    delta = channels(b[:,:86])-rel
    times = np.linspace(-1.95,0.,len(delta))
    return tint(residual((times,np.ones(len(times),dtype=bool),delta,origin),0.))

def job(seed):
    torch.set_num_threads(1)
    output = DEST/f'{seed}.json'
    if output.exists():
        return
    with patch.dict(SERIES,limite=SOURCE):
        trials2 = list(trials('limite',seed))
    r = trials2[1]
    for q in trials2:
        q.update(length=r['T']+4.9)
    scene = Counterfactual(r)
    refs = [tape(scene,dict(r,group=k),j+2) for j,k in enumerate(('origen','reposo'))]
    out = []
    for j,v in enumerate(trials2):
        meta,t,im,raw,path = tape(scene,v,j)
        assert all(np.array_equal(t,x[1]) for x in refs)
        tick = r['start']+r['T']+4.5
        n = np.searchsorted(t,tick+1.e-7,side='right')
        z = read(t[:n],im[:n],raw[:n],initial_frame(path))
        u = tint(residual(reference(z),tick))
        assisted = None
        if z:
            use = (z['support']>=.4)&(z['spread']<1.25)&(z['at']>tick-2.)
            if use.sum()>=12 and tick-z['at'][use][-1]<.3:
                m = z['m']
                idx = np.searchsorted(t,z['at'][use]-1.e-7)
                xy = (m['origin']+z['delta'][use]).astype('f')
                o = dict(pose=m['pose'],tip=[0.,0.,m['radius']])
                a,c = [read_patch(k[3][idx],xy,o)/255. for k in refs]
                assisted = ratio(a,z['rgb'][use],c)
        # Segundo diagnóstico, con posición y referencias conocidas en el mismo instante.
        idx = np.flatnonzero((t<=tick+1.e-7)&(t>tick-2.))
        xy = (np.asarray(meta['center'])+motion(t[idx]-meta['start'],meta)).astype('f')
        o = dict(pose=[0.]*5,tip=[0.,0.,8.])
        a,b,c = [read_patch(p[idx],xy,o)/255. for p in (refs[0][3],raw,refs[1][3])]
        den = (channels(a)-channels(c))[:,:25,1:]
        val = (channels(b)-channels(c))[:,:25,1:]
        optical = float(np.sum(den.mean(0)*val.mean(0))/max(1.e-6,np.sum(den.mean(0)**2)))
        out.append(dict(estimated=u,assisted=assisted,ideal=optical,level=r['level'] if j else v['level'],
            group=v['group'],seed=seed,video=meta['sha256'],at=tick,controls=[k[0]['sha256'] for k in refs]))
    save(output,out)

if __name__=='__main__':
    (DEST/'clips').mkdir(parents=True,exist_ok=True)
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','9'))) as pool:
        for i,_ in enumerate(pool.map(job,SOURCE),1):
            if i%12==0:
                print(i,round(time.monotonic()-start,1),flush=True)
