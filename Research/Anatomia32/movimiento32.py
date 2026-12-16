"""Separar el movimiento de la cámara de la retirada mediante una intervención pareada."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import sys

import numpy as np

from leer import motion, decode
from banco32 import Hand,video
from escena32 import shift
from retirada32 import BUILD,load,relative_motion


def build(seed):
    h = Hand(seed)
    rng = np.random.default_rng(seed+542000)
    fps = int(rng.choice([20,24,30]))
    with TemporaryDirectory() as root:
        tmp = Path(root)
        (tmp/'clips').mkdir()
        row = video(tmp,h,seed,0,'senal',h.index[0],4.,1.,22,fps)
        t,im = decode(tmp/'clips'/(row['key']+'.mp4'))
    truth = row['start']
    phase = rng.uniform(-3.,3.)
    u = np.maximum(0.,t-truth+rng.uniform(.29,.6))
    # La cámara comienza a moverse antes que el operador y vuelve al reposo.
    offset = np.column_stack([np.sin(17*u),np.sin(11*u+phase)-np.sin(phase)])
    offset *= rng.uniform(.8,2.6)*(np.minimum(1.,9*u)*np.exp(-u/.56))[:,None]
    jitter = im.copy()
    fake = np.repeat(im[np.argmin(abs(t-truth+.21))][None],len(t),axis=0)
    for k in np.flatnonzero(np.max(abs(offset),1)>.01):
        jitter[k] = shift(im[k],offset[k])
        fake[k] = shift(fake[k],offset[k])
    result = {}
    for name,frames in [('normal',im),('temblor',jitter),('sin_retirada',fake)]:
        seed_frame = motion(t,frames)
        # Conservar los fotogramas originales alrededor de la ráfaga igual que leer.sample.
        ids = np.arange(len(t))
        anchor = t[seed_frame]
        keep = ((t<anchor-.8)&(ids%5==0))|((t>=anchor-.8)&(t<=anchor+.96))|((t>anchor+.96)&(ids%max(1,round(fps/12))==0))
        q = (t[keep],frames[keep],int(np.searchsorted(t[keep],anchor)),fps)
        out = relative_motion(q,load(BUILD/'r32/partes32.pt'))
        result[name] = {k:None if out[k] is None else out[k]-truth for k in ['original','start']}
    return result


def summarize(dest):
    with ProcessPoolExecutor(8) as p:
        results = list(p.map(build,range(400001,400161),chunksize=3))
    report = {}
    for kind in results[0]:
        report[kind] = {}
        for k in ['original','start']:
            data = [r[kind][k] for r in results if r[kind][k] is not None]
            stats = dict(n=len(data),total=len(results))
            if kind!='sin_retirada' and data:
                a = np.abs(data)
                stats.update(hit=int((a<=.100001).sum()),mae=float(a.mean()),p95=float(np.quantile(a,.95)))
            report[kind][k] = stats
    print(report)
    (dest/'Movimiento.json').write_text(json.dumps(dict(summary=report,rows=results),indent=2)+'\n')


if __name__=='__main__':
    summarize(Path(sys.argv[1]))
