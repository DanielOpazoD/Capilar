"""Auditar referencias de luz y pertenencia de los puntos. Fuera de la inferencia."""
from concurrent.futures import ProcessPoolExecutor
from collections import defaultdict
import json,os,time
import numpy as np
from camara49 import Camera,motion
from banco50 import EXAM,HERE,OUT
from banco45 import load_track
from malla50 import projected,frame,FINE
from examen50 import sealed

REFS = ['local','9','36','153','85_distales','68_proximales']
SITES = ['contacto','falange']

def work(seed):
    folder = EXAM[0]
    cases = json.loads((folder/f'{seed}.json').read_text())
    hand = Camera(cases[0])
    owner = hand.owner
    idx,(a,b,c),_ = hand.layers[hand.target]
    strength = np.zeros_like(owner,dtype='f')
    strength.ravel()[idx] = np.linalg.norm(a+b+c,axis=1)
    strength /= max(1.e-6,float(strength.max()))
    out = []
    for r in cases:
        z = load_track(folder/(r['key']+'.npz'))
        end = frame(z)
        if not end:
            continue
        p = projected(folder/'clips'/(r['key']+'.mp4'),z,end)
        if p is None:
            continue
        age,rgb,coords,ok,width = p
        log = 100.*np.log(rgb.clip(.025,.98))
        log -= np.median(log[age>=8.75],axis=0,keepdims=True)
        x = .45*log[:,:,1]+log[:,:,2]-1.45*log[:,:,0]
        contact = x[:,:1089].reshape(len(x),33,33)
        contact = np.stack([np.median(contact[:,::j,::j].reshape(len(x),-1),axis=1) for j in (8,2,1)])
        ref = log[:,1089:].reshape(len(x),9,17,3)
        def avg(a):
            v = np.median(a.reshape(len(x),-1,3),1)
            return .45*v[:,1]+v[:,2]-1.45*v[:,0]
        blocks = [np.zeros(len(x)),avg(ref[:,::4,::8]),avg(ref[:,[0,3,5,8],::2]),avg(ref),
                  avg(ref[:,:5]),avg(ref[:,5:])]
        # Alineación en tiempo detectado, exactamente igual para todas las referencias.
        ix = np.abs(age[:,None]-FINE).argmin(0)
        corrected = contact[:,None,ix]-np.stack(blocks)[None,:,ix]
        # Solo auditoría geométrica con la escena verdadera después de retirar el dedo.
        true = age+z['m']['onset']-r['start']
        samples = np.flatnonzero(true>=r['release'])[::12]
        xy = coords[samples]-motion(true[samples],r)[:,None,:]*width/90.
        i,j = np.rint(xy).astype(int).transpose(2,0,1)
        inside = (i>=0)&(i<owner.shape[1])&(j>=0)&(j<owner.shape[0])
        i = i.clip(0,owner.shape[1]-1)
        j = j.clip(0,owner.shape[0]-1)
        profile = []
        for sub in (slice(None,1089),slice(1089,None)):
            own = np.where(inside,owner[j,i],-1)[:,sub]
            profile.append([np.mean(own==hand.target),np.mean((own>=0)&(own!=hand.target)),
                            np.mean(own<0),np.mean(np.where(inside,strength[j,i],0.)[:,sub])])
        out.append((r['variant'],corrected,profile))
    return seed,out

def evaluate():
    sealed()
    start = time.monotonic()
    groups = {}
    with ProcessPoolExecutor(int(os.getenv('NCPU','8'))) as pool:
        for seed,rows in pool.map(work,EXAM[1]):
            groups[seed] = {k:(c,p) for k,c,p in rows}
            if len(groups)%36==0:
                print(len(groups),round(time.monotonic()-start,2),flush=True)
    geo = np.array([p for cases in groups.values() for _,p in cases.values()])
    assert len(geo)==996
    result = dict(sites=SITES,geometry=['objetivo','vecino','fondo','amplitud_relativa'],
             n=len(geo),means=geo.mean(0).tolist(),proportion_neighbor_above_1pct=(geo[:,:,1]>.01).mean(0).tolist(),
             points=[25,289,1089],references=REFS)
    print(result)
    for a,b in [('base','brillo'),('camara','ambos'),('base','camara'),('brillo','ambos')]:
        pairs = [(v[a][0],v[b][0]) for v in groups.values() if a in v and b in v]
        e = np.abs(np.subtract(*zip(*pairs,strict=True))).mean(-1)
        u = e[:,:,3]-e[:,:,2]
        draws = np.random.default_rng(5021).integers(len(u),size=(5000,len(u)))
        result[a+'-'+b] = dict(n=len(pairs),errors=e.mean(0).tolist(),delta153_36=u.mean(0).tolist(),
             intervals=np.percentile(u[draws].mean(1),[2.5,97.5],axis=0).T.tolist())
        print(a,b,len(pairs),e.mean(0)[1].round(3))
    for root in (HERE/'datos',OUT):
        (root/'Referencias50.json').write_text(json.dumps(result,ensure_ascii=False,indent=1,allow_nan=False)+'\n')

if __name__=='__main__':
    evaluate()
