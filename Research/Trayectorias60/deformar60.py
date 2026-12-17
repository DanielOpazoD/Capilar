"""Experimento geométrico factorial con verdad por punto. Fuera del ajuste temporal."""
import cv2 as cv
import numpy as np
import json,os,sys
from concurrent.futures import ProcessPoolExecutor
from sklearn.metrics import roc_auc_score
from candidato59 import prev
from banco45 import load_track
from banco60 import ROOT,HERE,save,pool_init
from lateral59 import HANDS,FOLDER
from zonas60 import grid
from soporte60 import follow

def source(seed):
    rows = json.loads((FOLDER/f'{seed}.json').read_text())
    for j in (1,0,2,4,3,5,6,7):
        key = rows[j]['key']
        z = load_track(FOLDER/(key+'.npz'))
        if not z:
            continue
        m = z['m']
        pts = grid(m,np.zeros(2))[:25]
        if (pts<3).any() or (pts>[86,156]).any():
            continue
        t,_,raw = prev.decode(FOLDER/'clips'/(key+'.mp4'))
        k = np.argmin(abs(t-m['onset']-9.3))
        u = np.argmin(abs(z['at']-t[k]))
        if z['support'][u]>.4 and z['spread'][u]<1.25:
            return raw[k],pts+z['delta'][u],m['radius'],key

def challenge(seed):
    data = source(seed)
    if not data:
        return seed,None
    frame,points,radius,key = data
    center = points[12]
    rng = np.random.default_rng(seed+600)
    t = np.linspace(0.,1.,46,dtype='f')
    amplitude = rng.uniform(1.8,3.7)
    phi = rng.uniform(0.,2.*np.pi)
    phase = np.sin(2.*np.pi*t)*(1.-.25*t)
    def field(xy):
        # Cizallamiento no uniforme compuesto de dos funciones separables.
        x,y = (xy-center).T/radius
        return amplitude*np.c_[np.sin(2.05*y+phi),.8*np.sin(2.3*x-phi)]
    h,w = frame.shape[:2]
    xy = np.indices((h,w))[::-1].reshape(2,-1).T
    regions = field(xy)
    support = np.exp(-np.square((xy-center)/(radius*.59)).sum(1)).reshape(h,w,1)
    span = np.repeat(points[None],len(t),0)
    all_rows = []
    for move in [0,1]:
        actual = move*phase[:,None,None]*field(points)[None]
        stack,mask = [],[]
        for a in move*phase:
            # Invertir el mismo mapa directo utilizado para la verdad material.
            inv = xy-a*regions
            for _ in range(9):
                inv = xy-a*field(inv)
            coords = inv.reshape(h,w,2).astype('f')
            stack.append(cv.remap(frame,coords,None,cv.INTER_CUBIC,borderMode=cv.BORDER_REFLECT))
            mask.append(cv.remap(support.astype('f'),coords,None,cv.INTER_LINEAR))
        stack = np.stack(stack)
        mask = np.stack(mask)[...,None]
        for case in ['estable','tejido','brillo','mixto','oculto']:
            scenes = stack.copy()
            if case in ('tejido','mixto','oculto'):
                scenes += (1.-t[:,None,None,None])**3*mask*[36.,30.,5.]
            if case in ('brillo','mixto','oculto'):
                spot = center+np.c_[radius*1.9*(t-.5),radius*.19*np.sin(8.*t+phi)]
                d = (xy[None]-spot[:,None])/(radius*.27)
                scenes += 63.*np.exp(-(d*d).sum(2)).reshape(len(t),h,w,1)
            if case=='oculto':
                for k in range(9,21):
                    scenes[k] = cv.GaussianBlur(scenes[k],(0,0),2.9)
            scenes = scenes.clip(0.,255.).astype('f')
            shift,q = follow(scenes,span,radius,len(t)-1)
            diff = np.linalg.norm(shift-actual,axis=2)
            base = np.linalg.norm(actual,axis=2)
            centered = lambda u:u-u.mean(1,keepdims=True)
            values = np.stack([base,diff,q,np.linalg.norm(centered(actual),axis=2),
                               np.linalg.norm(centered(actual-shift),axis=2)],2)
            all_rows.append(values[:-1])
    return seed,np.stack(all_rows)

def aggregate(a):
    b,e,q,u,r = a.reshape(-1,5).T
    auc = roc_auc_score(b>1.5,-q) if (b>1.5).any() and (b<=1.5).any() else None
    return dict(n=len(e),base=b.mean(),local=e.mean(),baseRel=u.mean(),localRel=r.mean(),
        deriva=(e>1.5).mean(),fiables=(q>.60).mean(),errorAlta=((q>.60)&(e>1.5)).mean(),
        sinAjuste=(q<=.14).mean(),p95=np.percentile(e,95),
        auc=roc_auc_score(e>1.5,-q) if (e>1.5).any() and (e<=1.5).any() else None)

def main(pilot=False):
    hands = list(HANDS)[:8] if pilot else list(HANDS)[8:]
    pool_init()
    with ProcessPoolExecutor(int(os.getenv('NCPU','2')),initializer=pool_init) as pool:
        results = [(s,v) for s,v in pool.map(challenge,hands) if v is not None]
    a = np.stack([v for _,v in results])
    cases = [move+k for move in ('fijo-','movil-') for k in ('estable','tejido','brillo','mixto','oculto')]
    out = dict(hands=len(hands),used=len(a),seeds=[s for s,_ in results],conditions={})
    for j,k in enumerate(cases):
        r = aggregate(a[:,j])
        out['conditions'][k] = r
        print(k,*(round(x,3) if x is not None else '-' for x in r.values()))
    (HERE/'datos').mkdir(exist_ok=True)
    save(ROOT/'piloto-espacial.json' if pilot else HERE/'datos/Trayectorias.json',out)
    np.savez(ROOT/('piloto-geom.npz' if pilot else 'geom.npz'),samples=a,cases=cases)

if __name__=='__main__':
    main('piloto' in sys.argv)
