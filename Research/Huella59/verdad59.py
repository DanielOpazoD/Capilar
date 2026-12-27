"""Supervisión del simulador. Este módulo solo participa en entrenamiento y evaluación."""
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
import sys,os
import numpy as np
import cv2 as cv
from banco59 import ROOT,pool_init
from banco58 import ROOT as SRC
from historico58 import history
from banco51 import geometry,cam
from banco55 import fractions
from frente58 import physical
from huella47 import grid

def field_at(geo,r,m,t):
    hand,field,spot,axis = geo
    assert np.linalg.norm(np.array(r['spot_xy'])-spot)<.01, (r['key'],r['shift'],spot,r['spot_xy'])
    # La plantilla se define en coordenadas del pulpejo a la retirada, antes
    # de los movimientos de cámara, difuminada con la óptica del simulador.
    pts = grid(m,np.zeros(2))[:25]
    h,w = field.shape
    xy = ((pts+.5)*w/90.-.5).astype('f')
    def pixels(v):
        a = cv.GaussianBlur(v.astype('f'),(0,0),hand.sigma)
        return cv.remap(a,xy[:,0],xy[:,1],cv.INTER_LINEAR).reshape(-1)
    weight = pixels(field)
    loc = hand.layers[hand.target][0]
    t = np.maximum(t,0.)
    if 'wave' in r:
        # Onda con fracciones locales o escena espacialmente uniforme.
        fn = physical if 'marks58' in r else fractions
        curves,g,_,debt,goal = fn(hand,r,t)
        if r['wave']:
            gy,gx = np.divmod(loc,w)
            band = np.zeros_like(field)
            band[gy,gx] = g
            i = pixels(band).round().clip(0,12).astype(int)
            local = curves[:,i]
        else:
            local = np.repeat(debt[:,None],25,1)
        assert goal==r['T'] or abs(goal-r['T'])<.0001
    else:
        debt = cam.profile(t,r)
        q = np.zeros_like(field)
        q.ravel()[loc] = hand.local(r)[0]
        local = debt[:,None]*(1.+pixels(q)[None]*(1.-debt[:,None]))
        assert not r['T'] or abs(cam.profile(r['T'],r)-.10)<1.e-5
    if r['variant']=='nulo':
        weight *= 0.
    return weight,weight[None]*local,debt,pts,spot

def job(items):
    geo = {}
    out = []
    for j,r,m,t,at in items:
        shift = 0. if 'wave' in r else r['shift']
        if shift not in geo:
            geo[shift] = geometry(r,shift)
        target,curve,debt,_,_ = field_at(geo[shift],r,m,t)
        label = [r['seed'],r['T'] or 0.,bool(r['T'] and at>=r['start']+r['T']-1.e-7),
                 r['variant']=='nulo',r['spec'],r['variant']=='reanuda']
        out.append((j,target,curve,debt,label))
    return out

def build(key,pool):
    rows = history(key)
    with np.load(SRC/f'visitas-{key}.npz') as z:
        by = defaultdict(list)
        keys = z['keys']
        for j,(i,q,b,u) in enumerate(zip(z['idx'],keys,z['b'],z['u'],strict=True)):
            row = rows[i]
            assert q==row['key']
            m = row['reader']['m']
            r = {k:v for k,v in row.items() if isinstance(v,(bool,str,int,float,list,type(None)))}
            by[r['seed']].append((j,r,m,b[:,0]+u[0]-r['start'],u[1]))
    res = [v for group in pool.map(job,by.values(),chunksize=3) for v in group]
    j,y,d,p,g = map(np.stack,zip(*sorted(res,key=lambda v:v[0])))
    assert np.array_equal(j,np.arange(len(keys))) and np.isfinite(d).all()
    np.savez(ROOT/f'verdad-{key}.npz',y=y.astype('f'),d=d.astype('f'),p=p.astype('f'),g=g,keys=keys)
    print(key,len(res),len(by),np.sum(g[:,2]),np.mean(y),flush=True)

if __name__=='__main__':
    pool_init()
    with ProcessPoolExecutor(int(os.getenv('NCPU','3')),initializer=pool_init) as pool:
        for k in sys.argv[1:] or ['55','56','57']:
            build(k,pool)
