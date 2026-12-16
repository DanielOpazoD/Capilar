"""Escena de desarrollo seleccionada de forma reproducible sin consultar el examen."""
import base64
from collections import defaultdict
import json
import sys
from pathlib import Path

import cv2 as cv
import numpy as np
from scipy.ndimage import gaussian_filter1d
from campos35 import AXIS,ROOT,read
from laboratorio35 import gather,manifest
from evaluar35 import apply
from decidir35 import load
from optica35 import encode
from simular35 import deficit


def choose():
    a=apply(gather('elige'),load())
    groups=defaultdict(dict)
    for r in a:
        if 'final' in r:
            groups[r['group']][r['kind']]=r
    choices=[items for items in groups.values() if {'a','b','c','sinFoco','ruido'}<=set(items)]
    # Entre los casos completos más iluminados escoger el central por error
    # de la variante b. No seleccionar por la mejora frente al lector previo.
    choices.sort(key=lambda g:-g['b']['sweep'])
    high=choices[:max(1,len(choices)//2)]
    high.sort(key=lambda g:abs(g['b']['T']-g['b']['final']))
    return high[len(high)//2],len(choices),len(high)


def capture(r):
    cap=cv.VideoCapture(str(ROOT/'elige/clips'/(r['key']+'.mp4')),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,1])
    target=np.rint((r['start']+AXIS[::2])*r['fps']).astype(int)
    data=[]
    i=0
    try:
        while len(data)<len(target):
            ok,im=cap.read()
            if not ok:
                raise ValueError('Fotogramas insuficientes')
            if i==target[len(data)]:
                _,jpeg=cv.imencode('.jpg',im,[cv.IMWRITE_JPEG_QUALITY,91])
                data.append(base64.b64encode(jpeg).decode())
            i+=1
    finally:
        cap.release()
    return data


def create(out):
    family,n,high=choose()
    truth=manifest('elige')
    keys,_,x=read('elige')
    scale=json.loads((ROOT/'optica-forma.json').read_text())['scales']
    demo={}
    for k in ['a','b','c','sinFoco','ruido']:
        r=family[k]
        s=truth[r['key']]
        _,stats=encode(x[keys==r['key']],diagnostics=True)
        visible=stats['seen'][0]
        def smooth(m):
            return (gaussian_filter1d(stats[m][0]*visible,1.5)/gaussian_filter1d(visible,1.5).clip(.001)/scale[m]).round(4).tolist()
        demo[k]=dict(images=capture(s),seen=visible.astype(bool).tolist(),
                     T=r['T'],time=r['final'],base=r['stable'],origin=r['onset']-r['start'],
                     raw=smooth('color'),tissue=smooth('tissue'),
                     deficit=deficit(AXIS,s).round(5).tolist())
    b=family['b']
    payload=dict(examples=demo,axis=AXIS.round(4).tolist(),group=b['group'],
                 glove=b['glove'],n=b['n'],knot=b['knot'],selectedFrom=high,complete=n)
    print(b['group'],n,high,b['glove'],b['n'],[(k,round(q['time'],2),round(q['T'],2)) for k,q in demo.items()],flush=True)
    template=Path(__file__).with_suffix('.html').read_text()
    out.write_text(template.replace('/*DATOS*/',json.dumps(payload,allow_nan=False)))


if __name__=='__main__':
    create(Path(sys.argv[1]))
