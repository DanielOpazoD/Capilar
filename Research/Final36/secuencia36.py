"""Primer acuerdo entre cortes regulares del video. No usa el final verdadero ni la última toma."""
import argparse
import json
from pathlib import Path
import numpy as np
import torch
from observar36 import observe,decode
from inferir36 import score
from politica36 import load,decision,strict


def agree(a,b):
    return (a is not None and b is not None and b['second']==a['second']+1
            and abs(a['retirada_s']-b['retirada_s'])<=.12 and abs(a['t90_s']-b['t90_s'])<=.25
            and np.linalg.norm(np.subtract(a['point'],b['point']))<=.5*min(a['radius_px'],b['radius_px']))


def check(frames,second):
    meta,x=observe(*frames)
    if x is None:
        return None
    q={k:float(a[0]) for k,a in score(x[None]).items()}
    out=decision(q,load())
    if not strict(q,out):
        return None
    return dict(second=second,t90_s=out['final'],retirada_s=meta['onset'],
                point=meta['contact'],radius_px=meta['radius_px'],margin=out['radius'])


def scan(frames):
    t,small,precise=frames
    previous=None
    for at in range(4,41):
        n=int(np.searchsorted(t,at,side='right'))
        if n==0 or at-t[n-1]>.12:
            previous=None
            continue
        current=check((t[:n],small[:n],precise[:n]),at)
        if agree(previous,current):
            return dict(estado='acuerdo experimental',experimental=True,instante_video_s=at,
                        retirada_s=current['retirada_s'],t90_s=current['t90_s'],
                        fin_s=current['retirada_s']+current['t90_s'],
                        diferencia_s=abs(current['t90_s']-previous['t90_s']))
        previous=current
    return dict(estado='sin dos lecturas consecutivas concordantes',experimental=True)


def read(path):
    if not Path(path).is_file():
        return dict(estado='archivo inexistente',experimental=True)
    try:
        frames=decode(path)
    except ValueError:
        return dict(estado='video no legible',experimental=True)
    return scan(frames)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('video',type=Path)
    torch.set_num_threads(2)
    out=read(parser.parse_args().video)
    out['aviso']='Simulación de parada por prefijos. Sin validación clínica. No incluye latencia de cómputo.'
    print(json.dumps(out,ensure_ascii=False,allow_nan=False,indent=2))
