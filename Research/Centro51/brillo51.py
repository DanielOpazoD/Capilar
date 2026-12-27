"""Intervenciones del piloto sobre reflejo y posición. Separadas del motor entrenado."""
from concurrent.futures import ProcessPoolExecutor
import os,json
import cv2 as cv
import numpy as np
from seguir51 import motion,locate,UV,sample
from curvas51 import deadline
from preparar51 import files,cases
from banco45 import load_track
from banco51 import ROOT,save
from sitio51 import undo
from seguir51 import projection

def alternate(v):
    end = v['end']
    # Comparar la trayectoria a lo largo de 8 bloques sin volver a elegir
    # el punto más blanco de cada fotograma.
    anchors = np.linspace(.72,end-.24,8)
    ix = np.argsort(abs(v['age'][:,None]-anchors[None]),axis=0,kind='stable')[:4].T.ravel()
    p = np.vstack([UV*v['r'],v['shaft']])
    rgb,inside = sample([v['images'][i] for i in ix],v['mat'][ix],p)
    rgb = np.median(rgb.reshape(8,4,-1,3),axis=1)
    n = len(UV)
    logs = 100.*np.log(rgb.clip(.025,.98))
    rel = logs[:,:n]-np.median(logs[:,n:],axis=1,keepdims=True)
    red,g,b = np.moveaxis(rel,2,0)
    c = .45*g+b-1.45*red
    rr,gg,bb = np.moveaxis(rgb[:,:n],2,0)
    skin = ((rr>.16)&(rr<.975)&(rr>1.04*gg)&(rr>1.08*bb)).mean(0)>.8
    factor = np.maximum(0.,1.-(UV**2).sum(1)/1.16)**.20
    reliable = (inside[:,:n].all(0)&skin)*factor/(1.+(np.ptp(red,axis=0)/9.)**2)
    # Aproximación a la cancelación de un aporte aditivo neutro en radiancia.
    gain = np.median(.45*(rr/gg.clip(.04))**2+(rr/bb.clip(.04))**2-1.45,0).clip(.1,4.)
    def solve(change):
        centers = []
        for delta in change[0]-change[1:]:
            val = cv.GaussianBlur((delta*reliable).reshape(41,41),(0,0),1.2).ravel()
            cap = max(2.5,float(np.percentile(val,96)))
            w = np.maximum(0.,np.minimum(val,cap)-max(1.8,.23*cap))**1.5
            if w.sum()>=80. and (w>0.).sum()>=48:
                centers.append(np.average(UV,axis=0,weights=w))
        if len(centers)<4:
            return
        estimate = np.median(centers,axis=0)
        inliers = np.linalg.norm(centers-estimate,axis=1)<.18
        if inliers.sum()<4 or np.linalg.norm(estimate)>.82:
            return
        return np.median(np.asarray(centers)[inliers],axis=0)*v['r']
    return solve(c),solve(c-gain*red)

def experiment(item):
    folder,r = item
    path,meta = files(folder,r)
    z = load_track(meta)
    e,h = json.loads((ROOT/'previa'/(r['key']+'.json')).read_text())
    end = deadline(z,e)
    if end is None:
        return
    v = motion(path,z,end)
    if v is None:
        return
    q = locate(v)
    initial = q['shift'] if q and q['spread']<=.24 and np.linalg.norm(q['shift'])<=.82*v['r'] else None
    def error(shift):
        if shift is None:
            return
        t = z['at'][v['ids']]
        good = t>=r['start']+r['release']
        xy = projection(v['mat'][good],np.array([shift]))
        site = undo(r,t[good],xy)[:,0]
        return float(np.median(np.linalg.norm(site-r['spot_xy'],axis=1))/v['r'])
    return r['spec'],[error(u) for u in (initial,*alternate(v))]

def main():
    tasks = [(f,r) for f,r in cases('piloto') if r['T']]
    with ProcessPoolExecutor(int(os.getenv('NCPU','4'))) as pool:
        rows = [u for u in pool.map(experiment,tasks,chunksize=4) if u]
    table = {}
    for lit in (False,True):
        b = np.array([v for k,v in rows if k==lit],dtype=float)
        for k in range(3):
            a = b[:,k]
            ok = np.isfinite(a)
            common = ok&np.isfinite(b[:,0])
            extra = ok&~np.isfinite(b[:,0])
            table[str((lit,k))] = dict(track=len(a),maps=int(ok.sum()),near=int((a<.25).sum()),
               median=float(np.nanmedian(a)),extra=int(extra.sum()),far=int((a>.5).sum()),
               extraNear=int((extra&(a<.25)).sum()),joint=int(common.sum()),
               paired=[float(np.median(b[common,j])) for j in (0,k)])
    print(json.dumps(table,indent=1))
    save(ROOT/'variantes-luz.json',table)

if __name__=='__main__':
    main()
