"""Extraer las mismas regiones del pulpejo y la falange en las visitas sucesivas."""
from concurrent.futures import ProcessPoolExecutor
import json
import os
import sys
import time
import numpy as np
import torch
from banco44 import ROOT,IDS
from registro44 import read_patch,decode,initial_frame,anchor,CLOCK,load as flow
from plantilla44 import templates,edges,offset


def aligned(t,small,precise,rest,m):
    ref = edges(small[m['index']])
    parts = templates(ref,m)
    if len(parts)<2:
        return None
    # No depender de un cuadro posterior a la fecha de decisión para elegir el más próximo.
    target = m['onset']+CLOCK
    idx = np.searchsorted(t,target-1.e-7)
    idx = idx[idx<len(t)]
    mask = (abs(t[idx]-target[:len(idx)])<=.079)&(t[idx]>=m['onset']+m['first']-1.e-7)
    idx = np.unique(idx[mask])
    if not len(idx):
        return None
    movement = [offset(edges(small[k]),parts) for k in idx]
    delta,support,spread = map(np.asarray,zip(*movement))
    pos = (m['origin']+delta).astype('f')
    o = dict(pose=m['pose'],tip=[0.,0.,m['radius']])
    rgb = read_patch(precise[idx],pos,o).astype('f')/255.
    z = dict(m=m,at=t[idx],rgb=rgb,delta=delta.astype('f'),
             support=support.astype('f'),spread=spread.astype('f'))
    # Canal aislado. Ningún estimador temporal ni de nivel recibe este color.
    if rest is not None:
        frame = np.ascontiguousarray((rest[:,:,::-1]*255.).astype('f'))
        shift,weight,_ = offset(edges(frame),parts)
        point = (m['origin']+shift).astype('f')[None,:]
        z.update(rest=read_patch(frame[None],point,o)[0]/255.,rest_support=float(weight))
    return z


def read(t,im,raw,rest):
    m = anchor(t,im)
    if m is None:
        return None
    return aligned(t,im,raw,rest,m)


def load(name,r):
    with np.load(ROOT/name/'estable'/(r['key']+'.npz'),allow_pickle=False) as f:
        if 'm' not in f:
            return None
        return dict(m=json.loads(str(f['m'])),**{k:f[k] for k in f.files if k!='m'})


def job(item):
    torch.set_num_threads(1)
    name,seed = item
    base = ROOT/name
    for r in json.loads((base/'manos'/f'{seed}.json').read_text()):
        path = base/'estable'/(r['key']+'.npz')
        if path.exists():
            continue
        file = base/'clips'/(r['key']+'.mp4')
        obs = flow(name,r)
        rec = None
        if obs:
            rec = aligned(*decode(file),obs['rest'],obs['m'])
        if rec:
            rec['m'] = json.dumps(rec['m'],allow_nan=False)
        with path.with_suffix('.part').open('wb') as fp:
            np.savez(fp,**(rec or {}))
        path.with_suffix('.part').replace(path)


if __name__=='__main__':
    with ProcessPoolExecutor(int(os.getenv('NCPU','8'))) as pool:
        for name in sys.argv[1:]:
            base = ROOT/name
            (base/'estable').mkdir(exist_ok=True,parents=True)
            start = time.monotonic()
            while not (base/'manos'/f'{IDS[name].stop-1}.json').is_file():
                if time.monotonic()-start>1500:
                    raise TimeoutError(name)
                time.sleep(2)
            total = sum(len(json.loads((base/'manos'/f'{i}.json').read_text())) for i in IDS[name])
            while len(list((base/'registro').glob('*.npz')))<total:
                if time.monotonic()-start>1500:
                    raise TimeoutError(name)
                time.sleep(2)
            for i,_ in enumerate(pool.map(job,((name,s) for s in IDS[name])),1):
                if i%24==0 or i==len(IDS[name]):
                    print(name,i,len(IDS[name]),round(time.monotonic()-start,1),flush=True)
