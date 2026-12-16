"""Reabrir los MP4 emitidos, recortarlos sin recodificar y alterar el material posterior."""
import json
from concurrent.futures import ProcessPoolExecutor
import os
from pathlib import Path
import tempfile
import time
import numpy as np
import torch
from analizar39 import inspect,read,policy
from prefijos39 import ROOT,decode,initial_frame
from referencia36 import cut
from observar39 import save


def run(record):
    torch.set_num_threads(1)
    key = record['key']
    dst = ROOT/'relecturas'/(key+'.json')
    if dst.is_file():
        return json.loads(dst.read_text())
    path = ROOT/record['bank']/'clips'/(key+'.mp4')
    t,im,precise = decode(path)
    fps = round(1/np.median(np.diff(t)))
    cfg = policy()['main']
    rest = initial_frame(path)
    event = record['value']
    n = int(event['at']*fps)+1
    assert n<len(t) and abs(t[n-1]-event['at'])<.001
    a = inspect(t,im,precise,rest,cfg)
    with tempfile.TemporaryDirectory() as tmp:
        short = Path(tmp)/'copia.mp4'
        cut(path,short,n)
        b = read(short)
        frames = len(decode(short)[0])
    shifted = []
    for delay in (.5,2.5):
        count = round(fps*delay)
        def pad(x):
            return np.concatenate([np.repeat(x[:1],count,axis=0),x[:-count]])
        value = inspect(t,pad(im),pad(precise),rest,cfg)
        drift = None if 'reason' in value or 'reason' in a else abs(value['t90']-a['t90'])
        shifted.append(dict(delay=count/fps,drift=drift))
    im[n:] = 255
    precise[n:] = 255.
    c = inspect(t,im,precise,rest,cfg)
    ok = ('t90' in a and 't90_s' in b and a['at']==b['confirmacion_en_archivo_s']
          and a['onset']==b['retirada_s'] and a['t90']==b['t90_s'] and a['contact']==b['contacto_xy_90x160'])
    delta = abs(a['t90']-event['t90']) if 't90' in a else None
    out = dict(key=key,n=n,frames=frames,identical=ok,tail=a==c,shifted=shifted,delta=delta,
               at=a.get('at')==event['at'],onset=a.get('onset')==event['onset'])
    save(dst,out)
    return out


def main():
    rows = [r for r in json.loads((ROOT/'cierres.json').read_text()) if r['label']=='39' and r['value']]
    (ROOT/'relecturas').mkdir(exist_ok=True)
    start = time.monotonic()
    results = []
    with ProcessPoolExecutor(int(os.getenv('NCPU','4'))) as pool:
        for i,item in enumerate(pool.map(run,rows),1):
            results.append(item)
            if i%8==0:
                print(i,len(rows),round(time.monotonic()-start,2),flush=True)
    out = dict(n=len(results),frames=sum(r['n']==r['frames'] for r in results),
               **{k:sum(r[k] for r in results) for k in ('identical','tail','at','onset')},
               max_delta=max(r['delta'] for r in results if r['delta'] is not None),shift=[])
    for i,delay in enumerate((.5,2.5)):
        arr = [r['shifted'][i]['drift'] for r in results]
        d = [x for x in arr if x is not None]
        out['shift'].append(dict(seconds=delay,lost=arr.count(None),same=d.count(0.),over=sum(x>=.5 for x in d),
                                 median=float(np.median(d)),peak=max(d)))
    print(out,flush=True)
    save(ROOT/'relecturas.json',out)


if __name__=='__main__':
    main()
