"""Desplazar huella y operador en el eje transversal sin desplazar el dedo observado."""
import json,os,time
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from unittest.mock import patch
import numpy as np
import torch
import simular33 as sim
from escena import palette as original
from fisica import tissue,intersect,unit,lighting
from escena import LIGHT
from camara49 import Camera,CASES,design,motion,decode,initial_frame,read,save_track,measure
from banco50 import ROOT,EXAM,HERE
from base49 import save
from examen50 import sealed

FOLDER = ROOT/'centro'
HANDS = range(1511001,1511097)
SHIFTS = (-3.2,0.,3.2)

def geometry(row,displace):
    # El generador original sitúa la huella sobre y=-0,8. Se cambia solo su
    # coordenada x en las coordenadas físicas del modelo elipsoidal.
    shape = []
    rng = np.random.default_rng(row['seed'])
    rng.integers(2)
    rng.choice([-1,1])
    n = 3 if rng.random()<.3 else 2
    target = rng.choice(n,2,replace=False)[0]
    def palette(d,center,rot,pigment,sat,delta):
        dep,p,norm,color,flash,w = original(d,center,rot,pigment,sat,delta)
        valid = np.isfinite(dep)
        if len(shape)==target and displace:
            x,y,_ = p[valid].T
            diff,shine,path = lighting(norm[valid],-unit(d[valid]),LIGHT)
            ridge = np.sin(13*np.hypot(x+.7,.72*(y-1))+.6*np.sin(x))
            creases = sum(np.exp(-((y-k-.04*x*x)/.22)**2) for k in (14,15.2,31))
            shade = diff*(.99+.022*ridge-.19*creases)
            w = np.exp(-(((x-displace)/5.6)**2+((y+.8)/6.4)**2)**1.45)
            u = np.linspace(0.,1.,4)
            colors = np.stack([tissue(.045-delta*w*s,pigment,path,sat) for s in u])
            coeff = np.linalg.solve(np.vander(u,increasing=True),colors.reshape(4,-1))
            coeff = coeff.reshape(colors.shape)*shade[:,None]
            coeff[0] += .052*shine[:,None]
            assert np.allclose(color[0],coeff[0],atol=1.e-6)
            color = coeff.astype('f')
        field = np.zeros_like(dep)
        field[valid] = w
        shape.append((field,center,rot))
        return dep,p,norm,color,flash,w
    with patch.object(sim,'palette',palette):
        hand = Camera(row)
    assert target==hand.target
    field,center,rot = shape[target]
    field[hand.owner!=target] = 0.
    def xyz(u):
        return center+rot@np.array([u,-.8,-6.6*np.sqrt(1.-(u/8.)**2-(.8/10.)**2)])
    def project(v):
        return v[:2]*270./v[2]+[44.5,79.5]
    hand.off = hand.off+(xyz(displace)-xyz(0.))
    return hand,field,project(xyz(displace)),project(xyz(0.))

def templates(seed):
    with patch.dict(CASES,sensor=(FOLDER,HANDS)):
        v = list(design('sensor',seed))
    return [dict(e,width=144,sweep=0.,spec=False,auto=True,crf=18) for e in (v[2],v[5])]

def work(seed):
    torch.set_num_threads(1)
    path = FOLDER/f'{seed}.json'
    if path.exists():
        return
    items = templates(seed)
    out = []
    template = None
    for x in SHIFTS:
        hand,field,spot,axis = geometry(items[0],x)
        assert field.max()>.75
        if template is None:
            template = hand.rest.copy()
        assert np.array_equal(template,hand.rest)
        for v in items:
            key = sha256(f"centro/{seed}/{x}/{v['variant']}".encode()).hexdigest()[:24]
            r = hand.render(dict(v,key=key,shift=x,spot_xy=spot.tolist(),axis_xy=axis.tolist()),FOLDER/'clips')
            file = FOLDER/'clips'/(key+'.mp4')
            t,im,raw = decode(file)
            rest = initial_frame(file)
            z = read(t,im,raw,rest)
            save_track(FOLDER/(key+'.npz'),z)
            old = measure(t,im,raw,rest)[0]['47']
            out.append(dict(r,cuts={'10':{'47':old}}))
    save(path,out)

if __name__=='__main__':
    sealed()
    (FOLDER/'clips').mkdir(exist_ok=True,parents=True)
    tag = FOLDER/'sello'
    h = sha256(Path(__file__).read_bytes()).hexdigest()
    if not tag.exists():
        tag.write_text(h)
    assert tag.read_text()==h
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','9'))) as pool:
        for i,_ in enumerate(pool.map(work,HANDS),1):
            if i%8==0:
                print(i,round(time.monotonic()-start,2),flush=True)
