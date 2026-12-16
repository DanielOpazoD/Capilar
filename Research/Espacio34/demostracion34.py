"""Ejemplos pedagógicos elegidos en desarrollo. Solo material sintético."""
from pathlib import Path
import base64
import json
import sys
import cv2 as cv
import numpy as np
import torch
from datos34 import ROOT,labels
from rejilla34 import grid
from red34 import infer
from decidir34 import load
from evaluar34 import infer_bank
from simular34 import deficit

KEYS=['3c2f08bce73aaa399ef570','2cedf6ba45af907fd9516a']


def prepare(r,result):
    k=r['key']
    with np.load(ROOT/'trazas/seleccion'/(k+'.npz')) as f:
        g=grid(f)
        t=f['t']
        c=f['xy']+f['tip'][2]*f['pose'][None,3:5]
        rad=float(f['tip'][2])
        roll=float(f['pose'][2])
    _,att=infer(g[None],'mapa',attention=True)
    w=att[0].mean(-1)
    start=result['onset']
    axis=g[:,-1]
    q=np.r_[[-2.5,-.7,0.,.12],axis]
    target=np.rint((start+q)*r['fps']).astype(int)
    stream=cv.VideoCapture(str(ROOT/'seleccion/clips'/(k+'.mp4')))
    frames=[]
    pos=0
    while len(frames)<len(target):
        ok,img=stream.read()
        if not ok:
            raise ValueError('Faltan cuadros')
        if pos==target[len(frames)]:
            sec=float(pos/r['fps']-start)
            j=len(frames)-4
            tracked=j>=0 and g[j,-2] and sec>=r['release']
            ix=int(np.argmin(abs(t-sec)))
            _,web=cv.imencode('.jpg',img,[cv.IMWRITE_JPEG_QUALITY,95])
            frames.append(dict(t=sec,image=base64.b64encode(web).decode('ascii'),
                               color=float(1-deficit(np.array([sec]),r)[0]) if sec>=0 else None,
                               xy=c[ix].tolist() if tracked else None,w=w[j].tolist() if tracked else None))
        pos+=1
    stream.release()
    return dict(frames=frames,T=r['T'],estimate=result['comun'],radius=rad,angle=roll)


if __name__=='__main__':
    torch.set_num_threads(2)
    truth=labels('seleccion')
    result={r['key']:r for r in infer_bank('seleccion',load())}
    assert all(truth[k]['seed']==620067 and truth[k]['n']==3 and truth[k]['glove'] for k in KEYS)
    data=[prepare(truth[k],result[k]) for k in KEYS]
    template=Path(__file__).with_suffix('.html').read_text()
    Path(sys.argv[1]).write_text(template.replace('/*DATOS*/',json.dumps(data,allow_nan=False)))
