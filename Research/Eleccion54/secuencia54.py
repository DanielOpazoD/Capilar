"""Desfase de trayectorias vecinas sin ángulo conocido. Comparación auxiliar por parejas."""
import numpy as np
from scipy.ndimage import gaussian_filter1d
from banco45 import load_track
from gradiente54 import map_at,X,Y
from desfase54 import DIR2,SECOND
from onda54 import HANDS,DIR,HERE
from banco54 import OUT
import json,csv,sys

def propagate(z):
    t,c,r,_,_,_,_ = map_at(z)
    c,r = [a[:,:25]-np.median(a[-8:,:25],0) for a in [c,r]]
    # Señal común con una contribución igual para cada fila o columna de la cuadrícula.
    def normal(x,reg):
        s = np.median(x[:4],0)
        return x/np.maximum(1.,(1.-reg)*s+reg*np.median(s))
    def plane(x):
        return np.array([x@X,x@Y])/50.
    def component(x):
        u = np.median(x,axis=1)
        v = -np.gradient(gaussian_filter1d(u,3),.1)
        return u,v
    def partial(x):
        u,v = component(x)
        design = np.stack([np.ones_like(t),u,v],1)
        return np.linalg.solve(design.T@design+np.diag([.3,.7,1.]),design.T@x)[2]
    def sustained(x):
        # La caída se compara a diferentes separaciones temporales entre celdas vecinas.
        a = gaussian_filter1d(x,2,axis=0).reshape(-1,5,5)
        a = a-np.mean(a,axis=0,keepdims=True)
        a /= np.maximum(.10,np.std(a,axis=0))
        result = []
        for delta in (1,2):
            for k in (2,1):
                v = np.moveaxis(a,k,2)
                left,right = v[:,:,:-delta],v[:,:,delta:]
                u = np.mean([np.mean(left[:-lag]*right[lag:]-right[:-lag]*left[lag:],0) for lag in [3,6,10]],0)
                result.append(np.median(u))
        return np.array(result[:2])+np.array(result[2:])*.5
    a = normal(c,.12).clip(-.50,1.75)
    # Interferencia acromática variable. Restar movimiento diferencial del rojo local.
    r0 = r-np.median(r,1,keepdims=True)
    b = a-np.sum(r0*(a-np.median(a,1,keepdims=True)),0)/(np.sum(r0*r0,0)+18.)*r0
    def vector(x):
        h = x.reshape(5,5)
        return np.array([np.median(np.diff(h,axis=i)) for i in [1,0]])
    def growth(x):
        v = -np.gradient(gaussian_filter1d(x,2.6,axis=0),.1,axis=0)
        v = np.maximum(v-.04,0.)**1.5
        return t@v/np.maximum(.1,v.sum(0))
    methods = {}
    for name,x in [('color',a),('corregido',b)]:
        methods[name+'_retardo'] = plane(partial(x))
        methods[name+'_centro'] = plane(growth(x))
        methods[name+'_local'] = vector(np.trapezoid(x,t,axis=0))
        methods[name+'_vecinos'] = sustained(x)
        methods[name+'_area'] = plane(np.trapezoid(x,t,axis=0))
    angle = np.deg2rad(z['m']['pose'][2])
    rotation = np.array([[np.cos(angle),-np.sin(angle)],[np.sin(angle),np.cos(angle)]])
    return {k:rotation@v for k,v in methods.items()}

def collect(source,people):
    out = []
    for i in people:
        items = json.loads((source/f'{i}.json').read_text())
        for a,b in [items[:2],items[2:]]:
            if not a['probe'] or not b['probe']:
                continue
            u,v = [propagate(load_track(source/(r['key']+'.npz'))) for r in (a,b)]
            axis = [np.cos(a['direction']),np.sin(a['direction'])]
            u['original'] = np.array(a['probe']['color'])
            v['original'] = np.array(b['probe']['color'])
            row = dict(hand=i,delay=a['delay54'],spec=a['spec'])
            for k in u:
                row[k] = [float(np.linalg.norm(v[k])-np.linalg.norm(u[k])),float((v[k]-u[k])@axis)]
            out.append(row)
    return out

if __name__=='__main__':
    rows = collect(DIR,HANDS)
    for k in list(rows[0])[3:]:
        x = np.array([r[k] for r in rows])
        print(k,(x>0).sum(0),np.median(x,0).round(4))
