"""Comparar los lectores B y C de un archivo con el cálculo por lotes, sin compartir observaciones."""
import json
from concurrent.futures import ProcessPoolExecutor
import os
import sys
from pathlib import Path
import tempfile
import time
import numpy as np
import torch
import analizarB39
import analizarC39
from prefijos39 import ROOT,decode,initial_frame
from referencia36 import cut
from observar39 import save


def worker(job):
    variant,r = job
    reader = analizarB39 if variant=="B" else analizarC39
    torch.set_num_threads(1)
    name = r['key']
    path = ROOT/r['bank']/'clips'/(name+'.mp4')
    t,im,precise = decode(path)
    known = r['value']
    n = round(known['at']/np.median(np.diff(t)))+1
    assert abs(t[n-1]-known['at'])<.001 and n<len(t)
    rest = initial_frame(path)
    a = reader.inspect(t,im,precise,rest)
    with tempfile.TemporaryDirectory() as tmp:
        video = Path(tmp)/'corte.mp4'
        cut(path,video,n)
        b = reader.read(video)
        frames = len(decode(video)[0])
    im[n:] = 255
    precise[n:] = 255.
    c = reader.inspect(t,im,precise,rest)
    return dict(frames=frames==n,full=known==a,tail=a==c,
                identical=a is not None and b.get('t90_s')==a['t90'] and b.get('retirada_s')==a['onset']
                and b.get('confirmacion_en_archivo_s')==a['at'] and b.get('contacto_xy_90x160')==a['contact'])


if __name__=='__main__':
    variant = sys.argv[1] if len(sys.argv)>1 else 'B'
    if variant not in ('B','C'):
        raise ValueError(variant)
    events = [(variant,r) for r in json.loads((ROOT/f'cierres{variant}.json').read_text()) if r['value']]
    rows = []
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','6'))) as pool:
        for i,row in enumerate(pool.map(worker,events),1):
            rows.append(row)
            if i%10==0:
                print(i,len(events),round(time.monotonic()-start,1),flush=True)
    out = dict(n=len(rows),**{k:sum(r[k] for r in rows) for k in ("frames","full","tail","identical")})
    print(out)
    save(ROOT/f'relecturas{variant}.json',out)
