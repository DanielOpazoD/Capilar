"""Segunda lectura en la serie registrada sin normalizar por el final observado."""
from functools import lru_cache
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
from campos35 import AXIS
from observar36 import ROOT

SEEDS=(36223,36229)


def features(x):
    # Datos simultáneos de pulpejo, falange y fondo. Ninguna media temporal final.
    z=np.log(x[:,:,:261].reshape(len(x),len(AXIS),87,3).clip(.025,.985))
    shaft=z[:,:,50:68].mean(2)
    center=np.array([6,7,8,11,12,13,16,17,18])
    blocks=[shaft,z[:,:,77:86].mean(2)-shaft,z[:,:,86]-shaft,x[:,:,263:264]]
    for offset in (0,25):
        a=z[:,:,offset:offset+25]-shaft[:,:,None]
        c=a[:,:,center]
        red,green,blue=np.moveaxis(a,-1,0)
        ch=np.stack([green-red,blue-red,green-blue],-1)
        blocks.extend([c.mean(2),a.mean(2),a.std(2),ch.mean(2),ch.std(2),ch.min(2),ch.max(2),
                       a[:,:,:5].mean(2)-a[:,:,20:].mean(2),
                       a[:,:,::5].mean(2)-a[:,:,4::5].mean(2)])
    v=np.concatenate(blocks,2)
    m=x[:,:,-1]
    # Solo diferencias hacia atrás sobre señales válidas. Nada de rellenar huecos con el futuro.
    parts=[v,m[:,:,None],(m*AXIS)[:,:,None]/10.]
    for lag in (2,7,18):
        q=np.zeros_like(v)
        q[:,lag:]=(v[:,lag:]-v[:,:-lag])*m[:,:-lag,None]
        parts.append(q)
    return np.concatenate(parts,2).astype('f')*m[:,:,None]


class Left(nn.Module):
    def __init__(self,h,d):
        super().__init__()
        self.left=4*d
        self.net=nn.Sequential(nn.Conv1d(h,h,5,dilation=d),nn.BatchNorm1d(h),nn.SiLU(),nn.Conv1d(h,h,1))

    def forward(self,x):
        return x+self.net(F.pad(x,(self.left,0)))


class History(nn.Module):
    def __init__(self,dim):
        super().__init__()
        self.net=nn.Sequential(nn.Conv1d(dim,48,1),nn.BatchNorm1d(48),nn.SiLU(),
                               *(Left(48,d) for d in [1,2,4,8,16,4,2,1]),
                               nn.BatchNorm1d(48),nn.SiLU(),nn.Conv1d(48,5,1))

    def forward(self,x):
        y=self.net(x.transpose(1,2))
        return y[:,0],y[:,1],y[:,2],12.8*y[:,3].sigmoid(),F.logsigmoid(y[:,4])


def loss(out,m,t,d,axis):
    signal,passed,plateau,value,logd=out
    active=(axis[None]>=1.05)*m
    ok=active*(t[:,None]>0)
    elapsed=axis[None]-t[:,None]
    past=(elapsed>=.0)*ok
    def mean(x,mask):
        return (x*mask).sum()/mask.sum().clamp_min(1.)
    def ce(x,y):
        return F.binary_cross_entropy_with_logits(x,y.float(),reduction='none')
    def hub(x,y):
        return F.smooth_l1_loss(x,y,reduction='none',beta=.33)
    quality=mean(ce(signal,(t[:,None]>0).expand_as(m)),active)
    phase=mean(ce(passed,(elapsed/.20).sigmoid()),ok)+.5*mean(ce(plateau,d<=.01),ok)
    curve=mean(hub(logd,d.clamp(.0025,1.).log()),ok)
    mae=mean(hub(value,t[:,None].expand_as(value)),past*(1.+1.6*(elapsed<3.5)))
    steady=mean(hub(value[:,5:],value[:,:-5]),past[:,5:]*past[:,:-5])
    return .95*quality+.87*phase+.24*curve+.78*mae+.22*steady


@lru_cache(2)
def model(seed):
    w=torch.load(ROOT/'pesos'/f'historia-{seed}.pt',map_location='cpu',weights_only=True)
    net=History(len(w['mu']))
    net.load_state_dict(w['state'])
    return net.eval(),w['mu'],w['sd']
