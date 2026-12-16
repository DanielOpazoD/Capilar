"""Atención por posición y tiempo sobre zonas de tejido registradas. Un video por ejemplo."""
from functools import lru_cache
import numpy as np
import torch
from torch import nn
from scipy.ndimage import gaussian_filter1d,uniform_filter1d
from red33 import Layer,distribution,cost
from rejilla34 import N,ROOT

SEEDS=(34019,34031,34057)
ARMS=('promedio','fijo','mapa','parejas')
Y,X=np.mgrid[-1:1:5j,-1:1:5j].astype('f')
XY=np.stack([X,Y,X*X+Y*Y],2).reshape(1,1,25,3)
INNER=(XY[0,0,:,2]<=.55)


def chrom(q):
    r,g,b=np.moveaxis(q,-1,0)
    return np.stack([r,g-r,b-r,g-.50*(r+b)],-1)


def representation(data,arm):
    if arm not in ARMS:
        raise ValueError('Se desconoce el brazo de 34')
    size=len(data)
    z=data[:,:,:261].reshape(size,N,87,3)
    valid=data[:,:,-2:-1]
    axis=data[:,:,-1:]
    # Comparación temporal por punto. Se preservan el color absoluto y el desplazamiento.
    late=(axis>=(axis*valid).max(1,keepdims=True)-1.50)*valid
    early=(axis>=.48)*(axis<=1.07)*valid
    early=np.where(early.sum(1,keepdims=True)>0,early,valid*(valid.cumsum(1)<=3))
    def avg(v,m):
        return (v*m[...,None]).sum(1,keepdims=True)/m.sum(1,keepdims=True).clip(min=1.)[...,None]
    tail=avg(z,late)
    delta=z-tail
    prox=np.median(delta[:,:,50:68],2)
    far=np.median(delta[:,:,77:86],2)
    bg=delta[:,:,86]
    patches=delta[:,:,:50].reshape(size,N,2,25,3)
    means=patches.mean(3)
    # Referencias independientes y varias escalas de las curvas medias.
    refs=[prox,far,bg,means[:,:,0],means[:,:,1]]
    global_rgb=[chrom(v) for v in refs]
    for v in (means[:,:,0],means[:,:,1]):
        for ref in (prox,far,bg):
            c=chrom(v-ref)[:,:,1:]
            filt=gaussian_filter1d(c,1.65,axis=1,mode='nearest')
            amp=(filt*early).sum(1,keepdims=True)/early.sum(1,keepdims=True).clip(min=1.)
            global_rgb.extend([c,filt/np.maximum(abs(amp),.035),np.gradient(filt,axis=1)])
    global_rgb.extend([data[:,:,261:264],valid,axis,
                      z[:,:,:25].mean(2),z[:,:,50:68].mean(2),delta[:,:,50:86].std(2)])
    g=np.concatenate(global_rgb,axis=2).astype('f')
    # Preservar los 25 sitios en cada instante. Por brazo se cambia únicamente
    # qué información espacial ve la misma red, sin bajar su número de parámetros.
    a,b=patches[:,:,0],patches[:,:,1]
    if arm=='promedio':
        a,b=[np.broadcast_to(p.mean(2,keepdims=True),p.shape) for p in (a,b)]
    rel=chrom(a-prox[:,:,None])
    alt=chrom(b-prox[:,:,None])
    before=avg(rel,early)
    level=tail[:,:,:25]
    if arm=='promedio':
        level=np.broadcast_to(level.mean(2,keepdims=True),level.shape)
    base=level-level.mean(2,keepdims=True)
    local=np.concatenate([rel,alt,np.broadcast_to(before[:,:,:,1:],rel[:,:,:,1:].shape),
                          np.broadcast_to(base,rel[:,:,:,1:].shape)],axis=3)
    # Desacuerdo con el entorno del sitio a la misma hora.
    f=rel[:,:,:,1].reshape(size,N,5,5)
    neighborhood=uniform_filter1d(uniform_filter1d(f,3,axis=2),3,axis=3)
    local=np.concatenate([local,(f-neighborhood).reshape(size,N,25,1)],3)
    return g,local.astype('f')


def transform(grid,arm):
    parts=[representation(v,arm) for v in np.array_split(grid,(len(grid)+127)//128)]
    return tuple(np.concatenate(v) for v in zip(*parts,strict=True))


class Field(nn.Module):
    def __init__(self,n_global,n_local,dynamic=True):
        super().__init__()
        # Tres mapas separados por instante. El primero favorece el centro,
        # el segundo y tercero pueden privilegiar otras zonas al aparecer luz.
        self.dynamic=dynamic
        self.register_buffer('xy',torch.from_numpy(XY.copy()))
        self.patch=nn.Sequential(nn.Linear(n_local+3,12),nn.SiLU(),nn.Linear(12,8),nn.SiLU())
        self.heads=nn.Linear(8,3)
        self.links=nn.Linear(8,3,bias=False)
        w=48
        self.front=nn.Sequential(nn.Conv1d(n_global+3*(n_local+1),w,1),nn.BatchNorm1d(w),nn.SiLU(),
                                 Layer(w,1),Layer(w,2),Layer(w,4),nn.BatchNorm1d(w),nn.SiLU())
        self.mix=nn.Sequential(nn.Conv1d(w*3,w,1),nn.BatchNorm1d(w),nn.SiLU(),Layer(w,8),Layer(w,3),
                               Layer(w,1),nn.BatchNorm1d(w),nn.SiLU())
        self.curve=nn.Conv1d(w,3,1)
        self.gate=nn.Sequential(nn.Linear(3*w,w),nn.SiLU(),nn.Linear(w,1))

    def forward(self,g,v,valid):
        xy=self.xy.expand(len(g),N,25,3)
        h=self.patch(torch.cat((v,xy),3))
        # Las muestras de las mismas coordenadas comparten una estimación de
        # fiabilidad a lo largo de la trayectoria. Ajuste adicional por instante.
        z=(h*valid[:,:,None,None]).sum(1,keepdim=True)/valid.sum(1)[:,None,None,None].clamp_min(1.)
        prior=torch.stack([-xy[:,:,:,2],xy[:,:,:,2]*.30,xy[:,:,:,0]*.25],3)
        att=(self.heads(h if self.dynamic else z)+self.links(z)+prior).softmax(2)
        att=.96*att+.04/25.
        feat=att.transpose(2,3)@v
        focus=att.square().sum(2)
        y=torch.cat([g,feat.flatten(2),focus],2)
        u=self.front(y.transpose(1,2))
        def pool(a,b):
            weight=valid[:,None,a:b]
            return (u[:,:,a:b]*weight).sum(2,keepdim=True)/weight.sum(2,keepdim=True).clamp_min(1.)
        p=pool(0,6)
        q=pool(-12,None)
        r=u+self.mix(torch.cat([u,p.expand_as(u),q.expand_as(u)],1))
        gate=self.gate(torch.cat([r[:,:,:6].mean(2),r[:,:,6:22].mean(2),r.mean(2)],1))
        return self.curve(r).transpose(1,2),gate.flatten(),att


def scaled(g,v,stats):
    mu,sd,c,d=stats
    return ((g-mu)/sd).clamp(-6.,6.),((v-c)/d).clamp(-6.,6.)


@lru_cache(maxsize=18)
def model(arm,seed):
    path=ROOT/'pesos'/f'{arm}-{seed}.pt'
    obj=torch.load(path,weights_only=True,map_location='cpu')
    net=Field(*obj['dims'],dynamic=arm!='fijo')
    net.load_state_dict(obj['state'])
    return net.eval(),obj['stats']


@torch.inference_mode()
def infer(grid,arm,seeds=SEEDS,attention=False):
    out=[]
    maps=[]
    for subset in np.array_split(grid,(len(grid)+95)//96):
        g,v=map(torch.from_numpy,representation(subset,"mapa" if arm=="estable" else arm))
        t=torch.from_numpy(subset[:,:,-1])
        mask=torch.from_numpy(subset[:,:,-2])
        trials=[]
        weights=[]
        for seed in seeds:
            net,stats=model(arm,seed)
            raw,gate,a=net(*scaled(g,v,stats),mask)
            point,mass,avg,area=distribution(raw,t)
            width=(mass*(t-avg[:,None]).square()).sum(1).sqrt()
            trials.append(torch.stack([point,gate,width,avg,area],1).numpy())
            if attention:
                weights.append(a.numpy())
        out.append(np.stack(trials,1))
        if attention:
            maps.append(np.mean(weights,0))
    return (np.concatenate(out),np.concatenate(maps)) if attention else np.concatenate(out)
