"""Control negativo y referencia ideal del piloto. Este archivo no interviene en el lector."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import os,torch
from banco51 import ROOT,BANK,transport,save
from banco45 import load_track
from preparar51 import files
from curvas51 import temporal,track,context
from datos51 import group,cached,inputs
from seguir51 import motion,CORE,sample,projection
from combinaciones51 import load,infer,common,clocks,performance
from rasgos50 import describe
from scipy.ndimage import gaussian_filter1d

def oracle(r,v,t):
    # Centro verdadero convertido al marco del lector sin sustituir el seguimiento estimado.
    mat = v['mat']
    a = np.stack([transport(r,sec) for sec in t-r['start']])
    w = r['width']
    point = (np.array(r['spot_xy'])+.5)*w/90.-.5
    xy = (a[:,:,:2]@point+a[:,:,2]+.5)*90./w-.5
    residual = (xy-mat[:,:2])@np.array([1.,1.j])
    s = residual/(mat[:,2]+1.j*mat[:,3])
    return np.median(np.c_[s.real,s.imag],axis=0)

def ring(v,offset):
    theta = np.arange(48)*np.pi/24.
    outer = np.c_[np.cos(theta),np.sin(theta)]
    points = np.vstack([CORE@v['turn'],outer*.65,outer*.79])*v['r']+offset
    rgb,inside = sample(v['images'],v['mat'],points)
    r,g,b = np.moveaxis(rgb,2,0)
    visible = inside&(r>.14)&(r<.97)&(r>1.035*g)&(r>1.04*b)
    valid = visible.mean(0)>.93
    if valid[:49].sum()<35 or valid[49:].sum()<55:
        return
    logs = np.log(rgb.clip(.025,.99))*100.
    a = logs-np.median(logs[v['age']>=v['end']-1.],axis=0)
    c = .45*a[:,:,1]+a[:,:,2]-1.45*a[:,:,0]
    y = np.median(c[:,:49][:,valid[:49]],1)-np.median(c[:,49:][:,valid[49:]],1)
    y = gaussian_filter1d(y,2.,mode='nearest')
    amp = np.median(y[v['age']<=1.])
    if amp<4.:
        return
    below = np.flatnonzero(np.convolve((y<.1*amp).astype(float),np.ones(4),'valid')>=4)
    if not len(below):
        return
    return float(v['age'][below[0]])

def sample_control(r):
    folder = BANK['piloto'][0]
    d,e,_ = cached(r)
    base = inputs(d,e)
    path,meta = files(folder,r)
    z = load_track(meta)
    v = motion(path,z,base['at'])
    optical = d['shift']
    truth = oracle(r,v,z['at'][v['ids']])
    note = dict(key=r['key'],T=r['T'],ring=ring(v,optical),emitted=common(r),
               light=r['spec'],t=r['clocks'][0]['span'],age=r['T']+r['start']<=base['at'])
    for name,center in [('optico',optical),('ideal',truth),('espejo',-optical),('anatomico',np.zeros(2))]:
        q = track(v,center)
        if not q:
            continue
        s,good = temporal(q[0])
        if good<.72:
            continue
        u = base['u'].copy()
        u[0] = s
        x = base['x'].copy()
        x[0,:-6] = describe(s[None])[0]
        x[0,-6] = good
        note[name] = dict(base,u=u,x=x)
    return note

def main():
    torch.set_num_threads(1)
    tasks = [r for r in load('piloto') if r['T'] and r['clocks']]
    with ProcessPoolExecutor(int(os.getenv('NCPU','4'))) as pool:
        rows = list(pool.map(sample_control,tasks,chunksize=3))
    result = {}
    for mode in ['correccion','tardio']:
        items = [r for r in rows if (r['emitted'] if mode=='correccion' else r['t']>=9.8-1.e-7 and r['age'])]
        stats = {}
        def times(p):
            _,h,_,t,n = clocks(p)
            return .65*h+.35*n if mode=='correccion' else .5*(t+n)
        for site in ['espejo','ideal','anatomico','ring']:
            paired = [r for r in items if r.get(site) is not None and 'optico' in r]
            y = np.array([r['T'] for r in paired])
            def measure(k):
                if k=='ring':
                    return np.array([r[k] for r in paired])
                return np.array([times(p) for p in infer(group([r[k] for r in paired]),0)])
            u,q = measure('optico'),measure(site)
            agree = abs(q-u)<=.3
            stats[site] = dict(a=performance(u-y),b=performance(q-y),corr=float(np.corrcoef(u-y,q-y)[0,1]),
                within=int(agree.sum()),paired_miss=int((agree&(abs(u-y)>=.5)&(abs(q-y)>=.5)).sum()))
        result[mode] = stats
    save(ROOT/'falsacion.json',result)
    print(result)

if __name__=='__main__':
    main()
