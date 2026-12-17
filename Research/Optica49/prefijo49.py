"""Ajustar el instante declarado por 48T sin esperar cuadros posteriores a su emisión."""
import numpy as np
from motor48 import adjusted
from optica49 import optical
from reloj49 import summarize,forest
from luz49 import restore

def prefix(z,old):
    if not old or not z or z['m']['at']>old['at']+1.e-7:
        return
    e = adjusted(old)
    age = z['at']-z['m']['onset']
    valid = ((z['at']<=e['at']+1.e-7)&(age>=.45)&(z['support']>=.4)&(z['spread']<1.25))
    ids = np.flatnonzero(valid)
    length = e['at']-z['m']['onset']
    if len(ids)<27 or length<3.6 or age[ids[0]]>.85 or length-age[ids[-1]]>.35 or np.diff(age[ids]).max()>.55:
        return
    target = np.linspace(.6,length-.16,31)
    ix = np.argsort(abs(age[ids,None]-target),axis=0)[:3].T
    rgb = np.median(z['rgb'][ids[ix],:86],axis=1)
    if not np.isfinite(rgb).all():
        return
    info = [length,e['t90'],e['interval'],e['t90']/max(length,.1),length-e['t90'],e['radius'],
            e['branch']=='rápido',e['branch']=='color y fase 40C']
    return rgb,np.array(info,dtype='f')

def design(x,extra,net,params):
    c = restore(x,net,params) if net is not None else x[:,:,0]-np.median(x[:,-4:,0],1,keepdims=True)
    feat = summarize(x,c,extra)
    ratio = extra[:,1]/extra[:,0]
    sample = (.6+np.arange(31)[None,:]*(extra[:,:1]-.76)/30.)/extra[:,:1]
    local = abs(sample-ratio[:,None])
    k = local.argmin(1)
    r = np.arange(len(x))
    clocks = feat[:,[12,14,16,18,20,22]]
    abs_clocks = .6+(clocks-.6)*(extra[:,:1]-.76)/9.
    return np.c_[extra,abs_clocks,abs_clocks-extra[:,1:2],c[r,k],
                 c[r,(k-2).clip(0,30)]-c[r,(k+2).clip(0,30)],feat].astype('f')

def residual(x,m):
    z = forest(x,m,'h')
    return np.median(z,axis=1),np.std(z,axis=1)
