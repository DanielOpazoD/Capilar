"""Centro alternativo del cambio de color. Diagnóstico retrospectivo sin medir T90."""
from concurrent.futures import ProcessPoolExecutor
from collections import defaultdict
from pathlib import Path
import os,json
import numpy as np
import cv2 as cv
from banco45 import load_track
from banco50 import ROOT,HERE,OUT,EXAM
from centro50 import FOLDER
from malla50 import lattice,frame,native

U,V = np.meshgrid(np.linspace(-1.,1.,41),np.linspace(-1.,1.,41))
UV = np.stack([U.ravel(),V.ravel()],axis=1)

def observe(path,z):
    b = frame(z)
    if not b:
        return
    m = z['m']
    good = (z['at']<=b['at']+1.e-7)&(z['support']>=.4)&(z['spread']<1.25)
    stamps = z['at'][good]
    targets = np.concatenate([np.linspace(a,h,6) for a,h in ((.65,1.1),(2.,3.),(5.,6.),(8.,9.6))])
    gap = np.abs(stamps[:,None]-m['onset']-targets)
    which = np.argmin(gap,axis=0)
    if gap.min(0).max()>.24:
        return
    t,im = native(path,b['at'],m['onset']+.40)
    j = np.argmin(np.abs(t[:,None]-stamps[which]),axis=0)
    if abs(t[j]-stamps[which]).max()>.002:
        return
    h,w = im[0].shape[:2]
    r = m['radius']
    centers = lattice(m)
    points = np.vstack([centers[544]+r*UV,centers[1089:]])
    shift = z['delta'][good][which]
    xy = ((points[None]+shift[:,None]+.5)*[w/90.,h/160.]-.5).astype('f')
    inside = ((xy>0)&(xy<[w-1,h-1])).all(2).all(0)
    y = xy[:,:,1].clip(0,h-1)+h*np.arange(len(j),dtype='f')[:,None]
    a = cv.remap(np.vstack([im[k] for k in j]).astype('f'),xy[:,:,0].clip(0,w-1),y,cv.INTER_LINEAR)
    rgb = np.median(a.reshape(4,6,-1,3),axis=1)[:,:,::-1]/255.
    n = len(UV)
    lr,lg,lb = np.moveaxis(np.log(rgb.clip(.025,.98))*100.,2,0)
    c = .45*lg+lb-1.45*lr
    c = c[:,:n]-np.median(c[:,n:],axis=1,keepdims=True)
    rr,gg,bb = np.moveaxis(rgb[:,:n],2,0)
    red = lr[:,:n]-np.median(lr[:,n:],axis=1,keepdims=True)
    # Las paredes y el fondo, los brillos extremos y el movimiento residual
    # reciben poco peso. Se limita el radio de búsqueda, no la dirección.
    skin = ((rr>.16)&(rr<.975)&(rr>1.04*gg)&(rr>1.08*bb)).all(0)
    factor = np.maximum(0.,1.-(UV**2).sum(1)/1.16)**.20
    reliable = (inside[:n]&skin)*factor/(1.+(np.ptp(red,axis=0)/9.)**2)
    def location(delta):
        val = cv.GaussianBlur((delta*reliable).reshape(41,41),(0,0),1.2).ravel()
        cap = max(2.5,float(np.percentile(val,96)))
        weights = (np.maximum(0.,np.minimum(val,cap)-max(1.8,.23*cap)))**1.5
        if weights.sum()<80. or (weights>0.).sum()<48:
            return
        return np.average(UV,axis=0,weights=weights)
    candidates = [location(c[0]-other) for other in c[1:]]
    valid = [q for q in candidates if q is not None]
    if len(valid)<2:
        return
    center = np.median(valid,axis=0)
    return dict(delta=(center*r).tolist(),support=len(valid),spread=float(np.max(np.linalg.norm(valid-center,axis=1))))

def worker(item):
    kind,r = item
    folder = EXAM[0] if kind=='principal' else FOLDER
    z = load_track(folder/(r['key']+'.npz'))
    return observe(folder/'clips'/(r['key']+'.mp4'),z)

def compare(rows):
    old = np.asarray([r['geo']['predicted'] for r in rows])
    goal = np.asarray([r['geo']['truth'] for r in rows])
    radius = np.asarray([r['geo']['radius'] for r in rows])
    shift = np.asarray([r['diagnostic']['delta'] if r['diagnostic'] else [0.,0.] for r in rows])
    a,b = [np.linalg.norm(estimate-goal,axis=1)/radius for estimate in (old,old+shift)]
    hands = defaultdict(lambda:np.zeros(2))
    for r,diff in zip(rows,b-a,strict=True):
        hands[r['seed']] += [diff,1.]
    v = np.array(list(hands.values()))
    k = len(v)
    s = np.random.default_rng(5019).multinomial(k,np.ones(k)/k,size=5000)@v
    def result(x):
        return dict(mean=float(x.mean()),median=float(np.median(x)),p90=float(np.percentile(x,90)),
                    within025=int((x<.25).sum()),within05=int((x<.50).sum()))
    return dict(n=len(rows),support=sum(bool(r['diagnostic']) for r in rows),
          improved=int((b<a-1.e-6).sum()),worse=int((b>a+1.e-6).sum()),
          old=result(a),new=result(b),delta_ci=np.percentile(s[:,0]/s[:,1],[2.5,97.5]).tolist())

def run(name):
    rows = [r for r in json.loads((ROOT/('sitio-'+name+'.json')).read_text()) if r['geo']]
    with ProcessPoolExecutor(int(os.getenv('NCPU','8'))) as pool:
        for r,value in zip(rows,pool.map(worker,[(name,r) for r in rows],chunksize=4),strict=True):
            r['diagnostic'] = value
    (ROOT/('optico-'+name+'.json')).write_text(json.dumps(rows,allow_nan=False,ensure_ascii=False))
    report = dict(total=compare(rows),issued=compare([r for r in rows if r['has']]))
    if name=='desplazado':
        for side in ('centro','lateral'):
            report[side] = compare([r for r in rows if (r['shift']==0.)==(side=='centro')])
    else:
        for k in ('base','brillo','ambos','camara','reanuda'):
            report[k] = compare([r for r in rows if r['variant']==k])
    for folder in (OUT,HERE/'datos'):
        (folder/('Localizacion-'+name+'.json')).write_text(json.dumps(report,indent=1,allow_nan=False)+'\n')
    print(name,report['total'],flush=True)

if __name__=='__main__':
    run('principal')
    run('desplazado')
