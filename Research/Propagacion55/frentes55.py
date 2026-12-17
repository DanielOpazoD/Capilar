"""Prueba de propagación en tomas completas, totalmente separada del permiso de emisión."""
from scipy.ndimage import gaussian_filter1d
import numpy as np
import json,sys
from gradiente54 import X,Y,map_at
from secuencia54 import propagate
from banco45 import load_track
from banco55 import ROOT,BANK,files,save

def plane(a):
    return np.stack([a@X,a@Y],axis=-1)/50.

def fingerprint(z):
    data = map_at(z)
    if data is None:
        return None
    t,c,r,speed,light,dg,db = data
    # Triangulación por tiempo relativo. Eliminar intercepto, amplitud y luz móvil
    # antes de estimar la contribución de la velocidad de la curva común.
    a,b = [q[:,:25]-np.median(q[-8:,:25],0) for q in [c,r]]
    center = np.median(a,1)
    scale = max(float(np.median(center[:5])),1.)
    u = gaussian_filter1d(center/scale,2.8)
    v = -np.gradient(u,.1)
    q = a/scale
    red = b-np.median(b,1,keepdims=True)
    mono = (q[:4].mean(0)-q[-4:].mean(0))/(.08+abs(np.diff(q,axis=0)).sum(0))
    rw = (.1+mono.clip(0.,1.))/(1.+(np.ptp(b,axis=0)/6.)**2)
    lag = []
    for i in range(25):
        x = np.column_stack([np.ones(len(t)),u,v,red[:,i],np.median(b,1)])
        beta = np.linalg.solve(x.T@x+np.diag([.05,.025,.15,4.,5.]),x.T@(q[:,i]-u))
        lag.append(beta[2]/np.clip(1.+beta[1],.65,1.55))
    pos = np.column_stack([X,Y,np.ones(25)])
    def solve(w):
        return np.linalg.solve((pos.T*w)@pos+.06*np.eye(3),(pos.T*w)@lag)
    weights = rw.copy()
    for _ in range(3):
        model = solve(weights)
        weights = rw/np.maximum(1.,abs(lag-pos@model)/.20)
    alpha = np.deg2rad(z['m']['pose'][2])
    rot = np.array([[np.cos(alpha),-np.sin(alpha)],[np.sin(alpha),np.cos(alpha)]])
    before = propagate(z)
    color = before['corregido_vecinos']
    joint = rot@model[:2]
    # Evidencia luminosa y amplitud global se registran por separado.
    zc = np.trapezoid(np.linalg.norm(plane(b),axis=1),t)
    return dict(vecinos=color.tolist(),plano=joint.tolist(),amplitud=float(np.median(center[:5])),
        luz=float(zc),monotonia=float(np.median(mono)),concordancia=float(color@joint),
        demora=np.round(lag,4).tolist(),brillo=np.round(np.ptp(b,axis=0),3).tolist())

def audit(bank):
    folder,ids = BANK[bank]
    values = {}
    for seed in ids:
        a = json.loads((folder/f'{seed}.json').read_text())
        for r in a:
            values[r['key']] = fingerprint(load_track(files(folder,r)[1]))
    save(ROOT/f'mapas-{bank}.json',values)
    print(bank,len(values),sum(bool(v) for v in values.values()))

if __name__=='__main__':
    audit(sys.argv[1])
