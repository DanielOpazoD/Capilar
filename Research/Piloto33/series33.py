"""Color observado y referencias espaciales por tiempo. Sin etiquetas de simulación."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
import os
import json

import numpy as np
from scipy.ndimage import gaussian_filter1d
from optica27 import INNER,OUTER
from extraer33 import ROOT,BUILD,HIST,source

CHANNELS=('u','f','a')
N=112


def series(rgb,o,horizon=14.):
    # Solo entran los tiempos desde la retirada. Evitar cualquier acceso a
    # la cola externa, incluso por el borde del filtro de suavizado.
    use=o['t']<=horizon+1.e-6
    t=o['t'][use]
    if len(t)<8:
        raise ValueError('Sin trayectoria suficiente')
    level=rgb[use]/np.float32(255.)
    z=np.log(level.clip(.025,.985))
    tip=z[:,:25]
    alt=z[:,25:50]
    shaft=z[:,50:86]
    # Calcular los estadísticos de cada instante ANTES de restar un nivel
    # temporal. Centro, borde, otra malla, dos referencias y fondo.
    parts=[tip[:,INNER].mean(1),tip[:,OUTER].mean(1),alt[:,INNER].mean(1),
           alt[:,OUTER].mean(1),np.median(shaft[:,:18],axis=1),
           np.median(shaft[:,27:],axis=1),z[:,-1]]
    parts.extend([tip[:,INNER].std(1),alt[:,INNER].std(1),shaft.std(1)])
    for patch in (tip,alt):
        q=patch.reshape(len(t),5,5,3)
        parts.extend([q[:,0].mean(1)-q[:,-1].mean(1),q[:,:,0].mean(1)-q[:,:,-1].mean(1)])
    xy=o['xy'][use]
    pos=(xy-xy[:1])/float(o['tip'][2])
    parts.extend([pos,o['quality'][use],((level[:,:25]>.055)&(level[:,:25]<.96)).mean((1,2))])
    raw=np.column_stack(parts).astype('f')
    axis=np.linspace(.25,min(float(horizon),float(t[-1])),N)
    ids=np.searchsorted(t,axis).clip(1,len(t)-1)
    r=((axis-t[ids-1])/(t[ids]-t[ids-1])).clip(0,1)[:,None]
    smooth=gaussian_filter1d(raw,.63,axis=0,mode='nearest')
    v=smooth[ids-1]+r*(smooth[ids]-smooth[ids-1])
    valid=(np.min(abs(t[:,None]-axis),axis=0)<=.12)&(axis>=t[0]-1.e-5)
    return np.column_stack([v,valid,axis]).astype('f')


def view(x,anchored):
    # Idéntico número de entradas y mismo modelo en ambos tratamientos.
    # La referencia terminal solo se usa en los brazos con cero final.
    if x.ndim!=3 or x.shape[1:]!=(N,48) or not np.isfinite(x).all():
        raise ValueError('Color inválido')
    rgb=x[:,:,:21].reshape(len(x),N,7,3)
    axis=x[:,:,-1:]
    valid=x[:,:,-2:-1]
    tail=axis>=axis[:,-1:] - 1.4
    early=(axis>=.36)&(axis<=.86)
    mask=(tail if anchored else early)*valid
    if (mask.sum(1)<1).any():
        # Primera observación válida para retiradas lentas.
        ix=(mask.sum(1)[:,0]<1)
        mask[ix]=valid[ix]*(np.cumsum(valid[ix],axis=1)<=3)
    base=(rgb*mask[:,:,:,None]).sum(1,keepdims=True)/np.maximum(1,mask.sum(1,keepdims=True))[:,:,:,None]
    centered=rgb-base
    tip,ring,other,outer,prox,far,bg=[centered[:,:,i] for i in range(7)]
    blocks=[centered.reshape(len(x),N,-1)]
    for patch in [tip,other,tip-ring,other-outer,tip-prox,tip-far,tip-bg,other-prox]:
        r,g,b=patch.transpose(2,0,1)
        blocks.append(np.stack([g-r,b-r,g-.5*(r+b)],axis=2))
    # Guardar también el color absol. de la referencia. No perder el nivel
    # inicial o terminal al cambiar de coordenadas.
    absolute=np.broadcast_to(base.reshape(len(x),1,21),(len(x),N,21))
    instant=rgb[:,:,0]-rgb[:,:,4]
    return np.concatenate(blocks+[absolute,instant,x[:,:,21:]],axis=2).astype('f')


def one(file):
    with np.load(file) as f:
        if str(f['reason']):
            return file.stem,str(f['digest']),str(f['reason']),None
        o=dict(f)
    q=np.stack([series(o[tag],o) for tag in CHANNELS])
    diagnostics=np.array([float(o['onset']),len(o['t']),float(o['n_raw']),float(o['t'][-1]),
                          float(o.get('distance',0.)),float(o.get('mass',1.)),float(o.get('after',1.)),
                          float(o.get('confidence',1.))])
    return file.stem,str(o['digest']),'',(o['x'],q,diagnostics)


def pack(bank):
    files=sorted((ROOT/'trazas'/bank).glob('*.npz'))
    if not files or len(files)!=len(list((source(bank)/'clips').glob('*.mp4'))):
        raise ValueError('Banco incompleto '+bank)
    dest=ROOT/'series'
    dest.mkdir(exist_ok=True)
    with ProcessPoolExecutor(int(os.getenv('NCPU','5'))) as pool:
        rows=list(pool.map(one,files,chunksize=8))
    keys,hashes,reasons,data=zip(*rows,strict=True)
    old,curves,info=map(np.stack,zip(*(d for d in data if d is not None),strict=True))
    np.savez(dest/(bank+'.npz'),keys=keys,hashes=hashes,reasons=reasons,x=old,raw=curves,info=info)
    print(bank,len(keys),len(old),info[:,1:3].mean(0).round(2),flush=True)


def signals(bank):
    with np.load(ROOT/'series'/(bank+'.npz')) as f:
        return dict(f)


def baseline(x,historical=False):
    from predecir30 import estimates,apply
    from predecir31 import parameters,capture,outputs
    from reloj32 import adapt
    b=BUILD/'r30'
    times,scores,scale=estimates(b,x)
    policy=parameters(b,30)
    rows=apply(times,scores,scale,policy)
    keep=np.array([r['main'] is not None for r in rows])
    prior=np.array([r['candidate'] for r in rows])
    if historical:
        records=outputs(capture(b,BUILD/'r31',x,False),parameters(BUILD/'r31',31))
        for i,r in enumerate(records):
            if r:
                prior[i]=r['t90_s']
    else:
        prior=adapt(BUILD/'r32',x,prior)
    return dict(prior=prior,keep=keep,score=scores[:,policy['detector']])


def freeze_baseline(bank):
    import torch
    torch.set_num_threads(2)
    with np.load(ROOT/'series'/(bank+'.npz')) as f:
        x=f['x']
        result=baseline(x,bank in HIST)
        np.savez(ROOT/'series'/(bank+'-base.npz'),keys=f['keys'][f['reasons']==''],**result)
    print(bank,'cifras',int(result['keep'].sum()),flush=True)


if __name__=='__main__':
    for bank in sys.argv[2:]:
        (pack if sys.argv[1]=='extraer' else freeze_baseline)(bank)
