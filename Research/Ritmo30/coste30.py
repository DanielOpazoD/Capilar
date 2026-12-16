"""Compara los analizadores por archivo, con cargas en caliente y orden rotatorio."""
from pathlib import Path
import json
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter
import numpy as np
import torch
import analizar30,analizar29,observar25,observar30
from banco30 import register
from integridad29 import cases
from predecir30 import inputs,apply
from datos30 import load
import compacta30


def sample(b):
    s='elige30'
    register()
    src=sorted(cases(b,s),key=lambda r:r['key'])
    params=analizar30.parameters(b)
    k,_,t,q,w=inputs(b,s,params)
    est=dict(zip(k,apply(t,q,w,params),strict=True))
    tiny=dict(zip(k,compacta30.infer(b,load(b,s)[2]),strict=True))
    groups=[[],[],[],[]]
    for r in src:
        key=r['key']
        old=r['p'].get('time29')
        new=est.get(key,{}).get('main')
        ix=3 if r['control'] else (0 if old and new else 1 if new else 2)
        groups[ix].append((b/s/'clips'/(key+'.mp4'),[old,new,tiny.get(key)]))
    ans=[]
    for group,n in zip(groups,[6,2,2,2]):
        if len(group)<n:
            raise ValueError('Muestra de desarrollo insuficiente')
        ans.extend(group[:n])
    return ans


def parity(a,c):
    if a.keys()!=c.keys():
        raise ValueError('Campos diferentes')
    for k,v in a.items():
        if not np.array_equal(v,c[k],equal_nan=True):
            raise ValueError('Cambio en '+k)


def test(b):
    paths=sample(b)
    model=observar30.pose(b.parent/'r24')
    methods=(lambda f:analizar29.analyze(f,b.parent)['tiempo29_s'],
             lambda f:analizar30.analyze(f,b)['t90_s'],
             lambda f:analizar30.analyze(f,b,'compacta')['compacta_s'])
    for fn in methods:
        fn(paths[0][0])
    observations=[]
    with TemporaryDirectory() as folder:
        for i,(src,ref) in enumerate(paths):
            hd=Path(folder)/src.name
            subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-i',str(src),'-an','-vf',
                            'scale=1080:1920:flags=bilinear','-c:v','libx264','-threads','6','-preset',
                            'ultrafast','-crf','17','-pix_fmt','yuv420p',str(hd)],check=True)
            for j,video in enumerate([src,hd]):
                parity(observar25.observe(video,model),observar30.observe(video,model))
                values=[None]*3
                durations=[0.]*3
                for step in range(3):
                    m=(i+j+step)%3
                    start=perf_counter()
                    values[m]=methods[m](video)
                    durations[m]=perf_counter()-start
                if j==0:
                    for m,(v,expected) in enumerate(zip(values,ref)):
                        if (v is None)!=(expected is None) or (v is not None and abs(v-expected)>1.e-4):
                            raise ValueError(f'Archivo distinto del lote {src.stem} {m} {v} {expected}')
                observations.append(dict(id=video.stem,hd=bool(j),seconds=durations,T90=values))
            print('Observaciones y lecturas verificadas',i+1,flush=True)
    out={'measurements':observations}
    for hd in (False,True):
        subset=[r for r in observations if r['hd']==hd]
        results={}
        for k,method in enumerate(['old','main','compact']):
            def summary(x):
                return dict(n=len(x),median=float(np.median(x)) if x else None,
                            p90=float(np.quantile(x,.9)) if x else None)
            d={}
            for state in ('all','read','reject','common'):
                x=[r['seconds'][k] for r in subset if state=='all'
                   or (state=='common' and all(r['T90'][:2]))
                   or (state=='read' and r['T90'][k]) or (state=='reject' and not r['T90'][k])]
                d[state]=summary(x)
            results[method]=d
        out['HD' if hd else 'original']=results
    for i,m in enumerate(['old','main','compact']):
        pairs=[(a['T90'][i],c['T90'][i]) for a,c in zip(observations[::2],observations[1::2])]
        delta=[abs(a-c) for a,c in pairs if a and c]
        out[m]=dict(paired=len(delta),flips=sum((a is None)!=(c is None) for a,c in pairs),
                    medianChange=float(np.median(delta)) if delta else None,maxChange=max(delta,default=None))
    return out


if __name__=='__main__':
    torch.set_num_threads(2)
    results=test(Path(sys.argv[1]))
    Path(sys.argv[2]).write_text(json.dumps(results,indent=2,allow_nan=False)+'\n')
