"""Corregir el T90 con patrones de recuperación aprendidos de otras manos."""
from pathlib import Path
from hashlib import sha256
import time
import json
import torch
import numpy as np

WIDTHS = (.15,.3,.6,1.,2.,5.,12.)
PENALTY = (.003,.01,.03,.1,.3,1.,3.)
WEIGHTS = (.25,.50,.75,1.)
VIEWS = ('tiempo','relojes','perfil','perfil_alineado','color','huella','contexto',
         'gradiente','forma_y_relojes','conjunto')


def features(a,f,t):
    # Perfiles del mismo pulpejo en segundos absolutos y en fracción del reloj.
    signal = a[:,:,2:4]
    points = a[:,:,0]
    relative = t[:,None] * np.linspace(.15,1.7,24)
    aligned = np.stack([np.interp(r,u,v) for r,u,v in zip(relative,points,signal[:,:,1])])
    frac = a[:,:,3]
    def shape(z):
        return np.c_[z,np.diff(z,axis=1)*2.]
    clocks = np.c_[t, f[:,:9]-t[:,None],f[:,27:30]]
    color = a[:,:,[2,3,4,5,6,7,8,14,15,18]].reshape(len(a),-1)
    support = a[:,:,[9,10,11,12,13,16,19,22,23]].reshape(len(a),-1)
    gradients = np.c_[a[:,:,20:22].reshape(len(a),-1),np.diff(frac,axis=1)]
    z = [t[:,None],clocks,shape(frac),shape(aligned),color,support,f,gradients,
         np.c_[clocks,aligned,frac],np.c_[color,support,gradients,f]]
    if any(not np.isfinite(v).all() for v in z):
        raise ValueError('Datos no finitos.')
    return z


def dev(source,target):
    # Solo ejemplos del primer piloto. Ninguna variable de la nueva réplica.
    rows = json.loads((source/'registro.json').read_text())['rows']
    if {u['seed'] for u in rows} != set(range(1697001,1697081)):
        raise ValueError('Banco de desarrollo incorrecto.')
    with np.load(source/'lecturas.npz',allow_pickle=False) as s:
        r = [rows[i] for i in s['index']]
        valid = np.array([v['arms']['60']['valid'] for v in r])
        a,f = s['a'][valid],s['f'][valid]
    examples = [v for v,g in zip(r,valid) if g]
    hand = np.array([u['seed']-1697001 for u in examples])
    split = np.random.default_rng(6178).permutation(80)[hand]%5
    if len(examples)!=348 or any(len(set(split[hand==i])) != 1 for i in set(hand)):
        raise ValueError('Partición inválida.')
    np.savez_compressed(target,a=a,f=f,t=[u['arms']['60']['time'] for u in examples],
                        y=[u['goal'] for u in examples],part=split)


def solve(x,t,y,keep,query,device):
    mu = x[keep].mean(0,dtype='d')
    sd = x[keep].std(0,dtype='d').clip(.0001)
    transform = lambda a: torch.as_tensor(a,dtype=torch.float64,device=device)
    z = transform(((x-mu)/sd).clip(-4,4))
    u = z[keep]
    b = transform(np.c_[(y-t).clip(-2.,2.),y-t,y-5.])[keep]
    distance = lambda a: torch.cdist(a,u).square()/x.shape[1]
    scale = transform(WIDTHS)[:,None,None]
    penalty = transform(PENALTY)[:,None,None]
    kernel = torch.exp(-distance(u)/scale)
    query_kernel = torch.exp(-distance(z[query])/scale)
    eye = torch.eye(len(u),device=device,dtype=z.dtype)
    regular = kernel[:,None]+penalty*eye
    coeff,info = torch.linalg.solve_ex(regular,b)
    if torch.any(info!=0):
        raise ArithmeticError('Regresión singular.')
    pred = (query_kernel[:,None]@coeff).cpu().numpy()
    pred[:,:,:,2] += (5.-t[query])
    return pred,coeff,mu,sd,u


def fit(source,dest,device):
    start = time.perf_counter()
    with np.load(source,allow_pickle=False) as z:
        x = features(z['a'],z['f'],z['t'])
        t,y,part = (z[k] for k in ('t','y','part'))
    if len(t)!=348 or set(part)!=set(range(5)):
        raise ValueError('Desarrollo alterado.')
    strength = np.array(WEIGHTS)[None,None,None,:,None]
    base = np.abs(t-y)
    score = lambda d: (d<.5).mean(-1)-.25*d.mean(-1)
    prior_score = float(score(base))
    view_results = []
    for j,values in enumerate(x):
        delta = np.zeros((len(WIDTHS),len(PENALTY),3,len(t)))
        for k in range(5):
            rows = np.where(part==k)[0]
            pred,_,_,_,_=solve(values,t,y,np.where(part!=k)[0],rows,device)
            delta[:,:,:,rows] = pred.transpose(0,1,3,2)
        change = np.clip(delta[:,:,:,None]*strength,-1.5,1.5)
        err = abs(t[None]+change-y[None])
        scores = score(err)
        # Penalizar soluciones que ganen solo en una partición.
        byfold = np.stack([score(err[...,part==k])-score(base[part==k]) for k in range(5)])
        merit = scores-.25*byfold.std(0)
        choice = np.unravel_index(merit.argmax(),merit.shape)
        a,b,c,d = map(int, choice)
        view_results.append(dict(name=VIEWS[j],view=j,width=WIDTHS[a],reg=PENALTY[b],target=c,
                                 weight=WEIGHTS[d],index=[a,b,c],merit=float(merit[choice]),
                                 mae=float(err[choice].mean()),hits=int((err[choice]<.50).sum()),
                                 gains=byfold[(slice(None),)+choice].tolist()))
    winners = sorted([r for r in view_results if r['merit']>prior_score and
                      r['hits']>int((base<.5).sum()) and r['mae']<base.mean()],
                     key=lambda r:-r['merit'])[:3]
    # Promedio de hasta tres vistas diferentes, sin cambiar las admisiones.
    bundle = {'count':np.int32(len(winners))}
    for k,r in enumerate(winners):
        p = str(k)+'_'
        v = r['view']
        a,b,c = r['index']
        _,coeff,mu,sd,z=solve(x[v],t,y,np.arange(len(t)),np.array([0]),device)
        bundle.update({p+'w':coeff[a,b,:,c].cpu().numpy(),p+'mu':mu,p+'sd':sd,p+'z':z.cpu().numpy(),
                       p+'spec':np.array([v,r['width'],c,r['weight']])})
    np.savez_compressed(dest/'regla.npz',**bundle)
    report = dict(rows=len(t),candidates=len(VIEWS)*len(WIDTHS)*len(PENALTY)*3*len(WEIGHTS),
                  seconds=time.perf_counter()-start,views=view_results,selected=winners,device=device,
                  script=sha256(Path(__file__).read_bytes()).hexdigest(),
                  input=sha256(source.read_bytes()).hexdigest(),weights=sha256((dest/'regla.npz').read_bytes()).hexdigest())
    (dest/'ajuste.json').write_text(json.dumps(report,indent=2,allow_nan=False))
    return report


def predict(a,f,t,model):
    x = features(a,f,t)
    shifts = []
    for k in range(int(model['count'])):
        p = str(k)+'_'
        v,width,c,weight = model[p+'spec']
        q = np.clip((x[int(v)]-model[p+'mu'])/model[p+'sd'],-4,4)
        u = model[p+'z']
        distance = (np.sum(q*q,1)[:,None]+np.sum(u*u,1)-2.*q@u.T).clip(0.)/q.shape[1]
        delta = np.exp(-distance/width)@model[p+'w']
        if c==2:
            delta+=5.-t
        shifts.append(np.clip(weight*delta,-1.5,1.5))
    return t+np.mean(shifts,axis=0) if shifts else t.copy()
