"""Identidad de píxeles antes de la separación y estabilidad al recortar y sustituir la cola."""
from concurrent.futures import ProcessPoolExecutor
from itertools import groupby
import json
import os
import sys
import torch
from comprobar40 import replay,frame_scan
from banco43 import ROOT,save
from analizar43 import inspect
from analizarS41 import inspect as old
from salvaguarda41 import config as previous
from replica43 import DEST


def recheck(job):
    mode,row,root = job
    if mode=='41C':
        cfg = previous('41C')
        reader = lambda *args:old(*args,cfg)
    elif mode=='43':
        reader = inspect
    else:
        from extension43 import inspect_plus
        reader = inspect_plus
    return dict(replay(row,reader,root),mode=mode)


def twins(job):
    torch.set_num_threads(1)
    a,b,root = job
    paths = [root/'examen'/'clips'/(r['key']+'.mp4') for r in (a,b)]
    end = a['start']+a['stop']+(a['T']-b['duration'] if a['group']=='retoma' else 0.)
    count = frame_scan(paths,end,a['fps'])
    def before(r,m):
        return [e for e in r['predictions'][m]['trace'] if e[0]<=end+1.e-7]
    return dict(seed=a['seed'],group=a['group'],frames=count,
                same=all(before(a,m)==before(b,m) for m in ('41C','43')))


def verify(root):
    rows = json.loads((root/'cierres.json').read_text())
    pairs = []
    checks = []
    for seed,items in groupby(rows,lambda r:r['seed']):
        by = {r['group']:r for r in items}
        if 'normal' in by:
            for name in ('normal','retoma'):
                if name in by:
                    pairs.append((by[name],dict(by['parcial'],duration=by['normal']['T']),root))
    for r in rows:
        for mode in ('41C','43','43+'):
            e = r['predictions'].get(mode,{}).get('value')
            if e:
                checks.append((mode,dict(key=r['key'],bank=r['bank'],value=e),root))
    with ProcessPoolExecutor(int(os.getenv('NCPU','6'))) as pool:
        results = list(pool.map(twins,pairs))
        save(root/'pares.json',results)
        print(len(results),sum(x['frames'] for x in results),sum(x['same'] for x in results),flush=True)
        assert all(x['same'] for x in results)
        clips = []
        for i,t in enumerate(pool.map(recheck,checks),1):
            clips.append(t)
            if i%10==0:
                print(i,len(checks),flush=True)
    save(root/'relectura.json',clips)
    counts = {k:sum(x[k] for x in clips) for k in ('matches','shortened','tail')}
    print(len(clips),counts)
    assert all(v==len(clips) for v in counts.values())


if __name__=='__main__':
    verify(DEST if 'replica' in sys.argv else ROOT)
