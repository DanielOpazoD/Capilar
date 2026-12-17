"""Regresión posterior sobre manos inmóviles sin presión. Usa los tres ejemplos distribuidos."""
from pathlib import Path
import tempfile,subprocess
import cv2 as cv
import numpy as np
from banco60 import HERE,OUT,save,pool_init
from candidato59 import run as prior
from candidato60 import run,BASE
from elegido60 import tag,SELECTED

def create(src,dst,mode):
    cap = cv.VideoCapture(str(src))
    cap.set(cv.CAP_PROP_POS_MSEC,11500.)
    ok,im = cap.read()
    cap.release()
    assert ok
    h,w = im.shape[:2]
    y,x = np.indices((h,w))
    cmd = ['ffmpeg','-nostdin','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{w}x{h}',
           '-r','20','-i','pipe:0','-an','-c:v','libx264','-threads','1','-pix_fmt','yuv420p','-crf','16',str(dst)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        for i in range(300):
            t=i/20.
            a=max(0.,min(1.,(t-3.5)/2.))
            if mode=='fijo':
                v=im
            elif mode=='exposicion':
                v=im*(1.0-.32*np.sin(a*np.pi))
            elif mode=='balance':
                v=im*np.array([1.-.12*a,1.-.15*a,1.+.08*a])
            elif mode=='brillo':
                u=(x/w-.12-.76*a)**2+(y/h-.37)**2
                v=im+95.*np.exp(-u/.016)[:,:,None]
            proc.stdin.write(np.clip(v,0,255).astype('u1').tobytes())
    assert not proc.returncode

if __name__=='__main__':
    pool_init()
    rows=[]
    with tempfile.TemporaryDirectory() as tmp:
        for i in range(1,4):
            for mode in ['fijo','exposicion','balance','brillo']:
                clip=Path(tmp)/f'{mode}-{i}.mp4'
                create(OUT/f'Ejemplo-{i}.mp4',clip,mode)
                d=dict(ejemplo=i,condicion=mode)
                for k,f,arm in [('59',prior,BASE),('60',run,SELECTED)]:
                    e,_=f(clip,arm)
                    d[k]=bool(e)
                rows.append(d)
                print(d,flush=True)
    save(HERE/'datos/Controles.json',dict(sello=tag(),pruebas=rows))
