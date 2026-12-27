"""Decodificación independiente. Sin etiquetas del simulador ni número de escena."""
from pathlib import Path
import sys,cv2 as cv,numpy as np
from concurrent.futures import ProcessPoolExecutor
import os
cv.setNumThreads(1)

def decode(path):
    cap=cv.VideoCapture(str(path),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,1])
    if not cap.isOpened():raise ValueError('No se pudo abrir el vídeo')
    small=[]; t=[]
    while True:
        ok,im=cap.read()
        if not ok:break
        ts=cap.get(cv.CAP_PROP_POS_MSEC)/1000
        if ts>40:break
        if im.shape[1]>im.shape[0]:im=cv.rotate(im,cv.ROTATE_90_CLOCKWISE)
        small.append(cv.resize(im,(90,160),interpolation=cv.INTER_AREA))
        t.append(ts)
    cap.release()
    t=np.asarray(t)
    if len(t)<12 or not np.all(np.isfinite(t)) or not np.all(np.diff(t)>0):raise ValueError('Reloj incompleto')
    return t,np.array(small)

def motion(t,im):
    # Movimiento localizado de bordes, robusto a pequeños cambios globales.
    s=im[:,::2,::2].astype('int16')
    d=np.max(np.abs(s[1:]-s[:-1]),axis=-1)
    e=np.r_[0,np.mean(np.maximum(0,d-12),axis=(1,2))]
    # Dos ráfagas posibles. La última sostenida corresponde a la salida.
    smooth=np.convolve(e,np.ones(5),'same')
    threshold=max(.26,smooth.max()*.16)
    j=np.where((smooth>threshold)&(t<t[-1]-.28))[0]
    if not len(j):return 0
    parts=np.split(j,np.where(np.diff(t[j])>.26)[0]+1)
    a=parts[-1]
    ix=max(1,a[0]-1)
    while ix<len(e)-1 and e[ix]<max(.028,.025*max(e[a])):ix+=1
    return ix

def sample(path):
    t,im=decode(path)
    j=motion(t,im)
    # El cache guarda los primeros cuadros de la salida y muestras a ~12 Hz más tarde.
    keep=np.where((t<t[j]-.8)&(np.arange(len(t))%5==0) |
                  ((t>=t[j]-.8)&(t<=t[j]+.96)) |
                  ((t>t[j]+.96)&(np.arange(len(t))%max(1,round(1/(12*np.median(np.diff(t)))))==0)))[0]
    return t[keep],im[keep],int(np.searchsorted(keep,j)),1/np.median(np.diff(t))

def save(item):
    path,out=item
    if out.exists():return
    t,im,start,fps=sample(path)
    np.savez(out,t=t,im=im,start=start,fps=fps)

if __name__=='__main__':
    for src in map(Path,sys.argv[1:]):
        out=Path('cache')/src.parents[1].name/src.name
        out.mkdir(parents=True,exist_ok=True)
        videos=sorted(src.glob('*.mp4'))
        if not videos:raise ValueError(src)
        with ProcessPoolExecutor(int(os.getenv('THREADS','5'))) as pool:
            for i,_ in enumerate(pool.map(save,[(v,out/(v.stem+'.npz')) for v in videos],chunksize=3),1):
                if i%200==0 or i==len(videos):print(src,i,flush=True)
