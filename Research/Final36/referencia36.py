"""Comparar con 35 en el MP4 cortado sin recompresión y repetir la extracción ciega."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json
import os
import sys
import subprocess
import tempfile
import time

import numpy as np
import torch
from analizar35 import read,protect
from escenarios36 import ROOT,seeds,load
from observar36 import single


def cut(source,dest,n):
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',str(source),'-frames:v',str(n),
                    '-c:v','copy',str(dest)],check=True)


def worker(job):
    torch.set_num_threads(1)
    bank,key,audit=job
    path=ROOT/bank
    target=path/'referencia'/(key+'.json')
    if target.exists():
        return
    src=path/'clips'/(key+'.mp4')
    result={}
    with np.load(path/'datos'/(key+'.npz')) as f:
        items=json.loads(str(f['records']))
        signals=iter(f['matrices'])
    with tempfile.TemporaryDirectory() as folder:
        file=Path(folder)/'video.mp4'
        for i,r in enumerate(items):
            label=r['label']
            x=next(signals) if not r['reason'] else None
            # 35 comparte todas las comprobaciones previas y exige además 10 s.
            check=audit and r['reason']!='límite 40 s'
            possible=x is not None and r['last']>=10.
            record={}
            if possible or check:
                cut(src,file,r['count'])
                if check:
                    a,y=single(file)
                    if a['reason']!=r['reason']:
                        raise ValueError('Corte diferente en el archivo')
                    if x is not None:
                        np.testing.assert_allclose(x,y,rtol=0,atol=1.e-6)
                        assert a['onset']==r['onset']
                    record['verified']=True
                out,_=read(file,full_window=False)
                if not possible and 't90_s' in out:
                    raise ValueError('Se omitió una salida de 35')
                if 't90_s' in out:
                    record['raw']=out['t90_s']
                    if 't90_s' in protect(out):
                        record['prev']=out['t90_s']
            result[label]=record
    target.with_suffix('.part').write_text(json.dumps(result,allow_nan=False))
    target.with_suffix('.part').replace(target)


def run(bank):
    start=time.monotonic()
    folder=ROOT/bank
    (folder/'referencia').mkdir(exist_ok=True)
    pending=list(seeds(bank))
    with ProcessPoolExecutor(int(os.getenv('NCPU','4'))) as pool:
        while pending:
            ready=[]
            for s in pending:
                if not (folder/f'{s}.json').exists():
                    continue
                batch=load(bank,s)
                if all((folder/'datos'/(r['key']+'.npz')).exists() for r in batch):
                    ready.append(s)
                if len(ready)==12:
                    break
            if not ready:
                if time.monotonic()-start>3600:
                    raise TimeoutError(bank)
                time.sleep(3.)
                continue
            jobs=[(bank,r['key'],(s-seeds(bank)[0])%32==0) for s in ready for r in load(bank,s)]
            list(pool.map(worker,jobs))
            pending=[s for s in pending if s not in ready]
            print(bank,len(seeds(bank))-len(pending),round(time.monotonic()-start,2),flush=True)


if __name__=='__main__':
    for bank in sys.argv[1:]:
        run(bank)
