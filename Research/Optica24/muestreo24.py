"""Extrae una representación ciega de color y pose. No usa el simulador."""
import sys
import json
from pathlib import Path
from hashlib import sha256
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import cv2 as cv
from pose24 import pose_estimate
from lector import analyze
from campo import contact_order
from leer import sample
from extraer import traces
cv.setNumThreads(1)


def patches(frames,x,y,r,angle,u,v):
    """Promedios subpíxel de parches que se desplazan con la punta."""
    theta = np.radians(angle)
    a,b = np.meshgrid(np.linspace(-.10,.10,4),np.linspace(-.10,.10,4))
    xx = u[:,None]+a.ravel()
    yy = v[:,None]+b.ravel()
    ix = x[:,None,None]+r*(xx*np.cos(theta)-yy*np.sin(theta))
    iy = y[:,None,None]+r*(yy*np.cos(theta)+xx*np.sin(theta))
    result = []
    for i in range(0,len(frames),128):
        clip = frames[i:i+128]
        m = len(clip)
        mx = np.clip(ix[i:i+m],0,89).reshape(m,-1).astype('f')
        my = np.clip(iy[i:i+m],0,159).reshape(m,-1)+160*np.arange(m)[:,None]
        data = cv.remap(clip.reshape(-1,90,3),mx,my.astype('f'),cv.INTER_LINEAR)
        result.append(data.reshape(m,len(u),-1,3).mean(axis=2))
    return np.concatenate(result)[:,:,::-1].astype('f')


def fields(path, model):
    t,im,seed,fps = sample(path)
    z = traces(t,im,seed,fps,contact=contact_order)
    if z is None:
        return {}
    r,_,_,_,_,x,y = z['geometry']
    pose = pose_estimate(model,im[-1],(int(x),int(y),r))
    yaw,pitch,roll,dx,dy = pose
    keep = (z['t']>=.16)&(z['q']>.95)
    if keep.sum()<24:
        return dict(pose=pose,tip=[x,y,r])
    frames = im[-len(keep):][keep]
    u,v = z['u'][keep],z['v'][keep]
    a,b = np.meshgrid(np.linspace(-.51,.51,5),np.linspace(-.48,.48,5))
    channels = {}
    for name,ox,oy,angle in [('aligned',dx,dy,roll),('central',0,.13,0)]:
        channels[name] = patches(frames,u+ox*r,v+oy*r,r,angle,a.ravel(),b.ravel())
    # Muestra el tejido de la falange fuera del centro y los márgenes de la escena.
    a,b = np.meshgrid(np.linspace(-.76,.76,9),[1.36,1.79,2.2,2.62])
    shaft = patches(frames,u,v,r,roll,a.ravel(),b.ravel())
    bg = cv.resize(frames[:,:10].reshape(-1,90,3),(1,len(frames)),interpolation=cv.INTER_AREA)
    return dict(t=z['t'][keep],pose=pose,tip=[x,y,r],shaft=shaft,
                background=bg[:,0,::-1],onset=z['onset'],**channels)


def init(pose_path):
    import joblib
    global MODEL
    MODEL = joblib.load(pose_path)


def cache(job):
    path,folder = job
    result = fields(path,MODEL)
    prev = analyze(path)
    np.savez(folder/(path.stem+'.npz'),**result,previous=json.dumps(prev,allow_nan=False),
             digest=sha256(path.read_bytes()).hexdigest())


if __name__=='__main__':
    model,clips,out = map(Path,sys.argv[1:])
    out.mkdir(parents=True,exist_ok=False)
    files = sorted(clips.glob('*.mp4'))
    if not files:
        raise ValueError('Faltan vídeos')
    with ProcessPoolExecutor(7,initializer=init,initargs=(model,)) as pool:
        for i,_ in enumerate(pool.map(cache,((f,out) for f in files)),1):
            if i%72==0:
                print(out.name,i,flush=True)
