"""Muestras nativas del MP4. El índice de la mano solo se utiliza para agrupar las pruebas."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json,os,sys,time
import cv2 as cv
import numpy as np
from banco_gradiente57 import NEW,DEV,FOLDER
from banco57 import ROOT,files,pool_init
from huella47 import grid
from banco45 import load_track
from muestras56 import shot

X,Y = np.meshgrid(np.linspace(0,1,9),np.linspace(0,1,9))
XY = np.c_[X.ravel(),Y.ravel()]
COARSE = np.arange(81).reshape(9,9)[::2,::2].ravel()
# Comparador de 49 ubicaciones equiespaciadas, mismas dimensiones y extensión.
UNIFORM = np.array(np.meshgrid(np.linspace(0,1,7),np.linspace(0,1,7))).reshape(2,-1).T
EXTRA = np.setdiff1d(np.arange(49),[0,3,6,21,24,27,42,45,48])
ALL = np.vstack([XY,UNIFORM[EXTRA]])

def positions(m):
    g = grid(m,np.zeros(2))[:25]
    return g[0]+ALL[:,0:1]*(g[4]-g[0])+ALL[:,1:]*(g[20]-g[0])

def obtain(paths):
    path,track = paths
    z = track if isinstance(track,dict) else load_track(track)
    item = shot(z,None)
    if not item:
        return
    at,a,b = item
    m = z['m']
    t = z['at']-m['onset']
    good = np.flatnonzero((t>=.42)&(z['at']<=at+1.e-7)&(z['support']>=.4)&(z['spread']<1.25))
    wanted = np.argsort(abs(b[:,0:1]-t[good]),axis=1,kind='stable')[:,:3]
    idx,order = np.unique(good[wanted],return_inverse=True)
    times = z['at'][idx]
    pos = positions(m)[None]+z['delta'][idx,None]
    # La selección de un punto se basa en el registro disponible al corte.
    cap = cv.VideoCapture(str(path),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,1])
    quads = np.array([[0.,0.],[-1.,0.],[1.,0.],[0.,-1.],[0.,1.]])
    events = []
    try:
        while len(events)<len(idx) and cap.grab():
            j = len(events)
            tnext = cap.get(cv.CAP_PROP_POS_MSEC)*.001
            if tnext<times[j]-.001:
                continue
            if abs(tnext-times[j])>.001:
                raise ValueError(('Marca temporal incompatible',times[j],tnext))
            ok,frame = cap.retrieve()
            if not ok:
                raise OSError('Cuadro ausente')
            h,w = frame.shape[:2]
            scale = np.array([w/90.,h/160.])
            points = (pos[j]+.5)*scale-.5
            pix = points[:,None]+quads*max(.7,m['radius']*scale[0]*.065)
            if np.any(pix<0.) or np.any(pix>[w-1,h-1]):
                return
            values = cv.remap(frame,pix.astype('f'),None,cv.INTER_LINEAR)
            events.append(values.mean(1)[:,::-1])
    finally:
        cap.release()
    if len(events)!=len(idx):
        return
    rgb = np.median(np.stack(events)[order.reshape(46,3)],axis=1)
    native = np.rint(rgb*257.).astype('uint16')
    return native,a,b

def row(job):
    folder,r = job
    path,track = files(folder,r)
    assert sha256(path.read_bytes()).hexdigest()==r['sha256']
    return obtain((path,track))

def build(k,pool):
    bank = DEV if k=='entreno' else NEW
    rows = [(folder,r) for folder,ids in bank.values() for h in ids
            for r in json.loads((folder/f'{h}.json').read_text()) if r['slot'] in (1,2,4,5,6,7)]
    ok,signals = [],[]
    for j,v in enumerate(pool.map(row,rows,chunksize=4)):
        if v:
            signals.append(v)
            ok.append(j)
        if (j+1)%180==0:
            print(k,j+1,len(ok),flush=True)
    u,a,b = [np.stack(c) for c in zip(*signals)]
    np.savez(FOLDER/(k+'.npz'),u=u,a=a,b=b,ok=ok,seed=[r['seed'] for _,r in rows],
             slot=[r['slot'] for _,r in rows],keys=[r['key'] for _,r in rows])
    print(k,len(rows),len(ok),flush=True)

if __name__=='__main__':
    pool_init()
    FOLDER.mkdir(parents=True,exist_ok=True)
    with ProcessPoolExecutor(int(os.getenv('NCPU','4')),initializer=pool_init) as pool:
        for k in sys.argv[1:] or ['entreno','reserva']:
            build(k,pool)
