"""Descriptores de cada estado, sin usar el índice de cuadro, T90 ni tipo de cámara."""
import numpy as np
from scipy.ndimage import gaussian_filter1d


def features(s):
    base = s['base']
    delta = s['delta']
    n = len(delta)
    normalized = delta-base*s['exposure'][:,None,:]
    # La corrección aprende diferencias entre el camino lineal aproximado
    # y el sensor no lineal. Se conservan centro, periferia y testigos.
    sections = [np.array([6,7,8,11,12,13,16,17,18]),np.arange(25),np.arange(25,61)]
    columns = [s['raw'][:,None],s['saturation'][:,None],s['exposure'],s['bg'],
               s['displacement'],s['position'],s['confidence'][:,None]]
    for region in sections:
        g = s['glint'][:,region]
        r = s['residual'][:,region,:]
        diffuse = normalized[:,region,:]-g[:,:,None]*s['hue']
        static = base[region]
        columns.extend([np.broadcast_to(np.mean(static,axis=0),(n,3)),
                        g.mean(axis=1,keepdims=True),g.max(axis=1,keepdims=True),
                        normalized[:,region,:].mean(axis=1),diffuse.mean(axis=1),
                        (diffuse/(.035+static)).mean(axis=1),
                        np.std(diffuse,axis=1),np.mean(abs(r),axis=1)])
    return np.column_stack(columns)


def signal(model,s):
    result = model.predict(features(s))
    tail = s['t']>=s['t'][-1]-1.4
    return gaussian_filter1d(result-np.median(result[tail]),.8)
