"""Dos estimadores. El diferencial no conoce el orden ni la posición en el archivo."""
from functools import lru_cache
from hashlib import sha256
import os
import numpy as np
import torch
from torch import nn
from banco45 import ROOT

SEEDS = (4513,4523,4567)


class Sequence(nn.Module):
    def __init__(self,n):
        super().__init__()
        self.encode = nn.Sequential(nn.Linear(n,80),nn.SiLU(),nn.Linear(80,48))
        self.first = nn.Conv1d(97,64,5,padding=2)
        self.blocks = nn.ModuleList(nn.Sequential(nn.SiLU(),nn.Conv1d(64,64,5,dilation=d,padding=2*d),
                   nn.SiLU(),nn.Dropout(.09),nn.Conv1d(64,64,1)) for d in (1,2,4,8))
        self.curve = nn.Sequential(nn.SiLU(),nn.Conv1d(64,6,1))

    def forward(self,x,m):
        # El soporte depende solo de los cuadros del prefijo. La convolución
        # retrospectiva puede mirar a ambos lados dentro de ese mismo prefijo.
        v = self.encode(x)
        late = m*((m.sum(1,keepdim=True)-m.cumsum(1))<4.)
        base = (v*late[:,:,None]).sum(1)/late.sum(1,keepdim=True).clamp_min(1.)
        a = torch.cat((v,v-base[:,None],m[:,:,None]),2)*m[:,:,None]
        h = self.first(a.transpose(1,2))
        for block in self.blocks:
            h = h+block(h*m[:,None])
        d,s,p,a,b,c = self.curve(h).unbind(1)
        return d-2.,s.clamp(-3.,1.),p,a,b,c


class Differential(nn.Module):
    def __init__(self,n):
        super().__init__()
        self.pair = nn.Sequential(nn.Linear(n*2,96),nn.SiLU(),nn.Linear(96,64),nn.SiLU(),
                                 nn.Linear(64,48),nn.SiLU(),nn.Linear(48,2))

    def forward(self,a,b):
        delta = a-b
        mid = (a+b)*.5
        pos = self.pair(torch.cat((mid,delta),-1))
        neg = self.pair(torch.cat((mid,-delta),-1))
        # Diferencia impar y escala par. En dos imágenes idénticas el avance es 0.
        return .5*(pos[...,0]-neg[...,0]),(.5*(pos[...,1]+neg[...,1])).clamp(-3.,2.)


def path(k,s,folder='modelos'):
    return ROOT/folder/f'{k}-{s}.pt'


def digests(folder='modelos'):
    return {f'{k}-{s}':sha256(path(k,s,folder).read_bytes()).hexdigest()
             for s in SEEDS for k in ('curva','cambio')}


@lru_cache(None)
def get(k,s,folder):
    w = torch.load(path(k,s,folder),map_location='cpu',weights_only=True)
    cls = Sequence if k=='curva' else Differential
    net = cls(w['mu'].numel())
    net.load_state_dict(w['model'])
    return net.eval(),w['mu'],w['sd']


@torch.inference_mode()
def predict(x,mask,folder='modelos'):
    x,m = torch.as_tensor(x),torch.as_tensor(mask,dtype=torch.float32)
    if x.ndim==2:
        x = x[None].expand(len(mask),-1,-1)
    parts = []
    for seed in SEEDS:
        model,mu,sd = get('curva',seed,folder)
        d,s,p,a,b,c = model(((x-mu)/sd).clamp(-6.,6.),m)
        parts.append(torch.stack(((d.clamp(-6.,.1).exp()-.015).clamp_min(0.),s.exp(),
                         p.sigmoid(),a.sigmoid(),b.sigmoid(),c.sigmoid()),-1))
    out = torch.stack(parts)
    return torch.cat((out.mean(0),out.std(0)[:,:,:1]),-1).numpy()


@torch.inference_mode()
def pair(a,b,folder='modelos'):
    a,b = torch.as_tensor(a),torch.as_tensor(b)
    out = []
    for seed in SEEDS:
        net,mu,sd = get('cambio',seed,folder)
        mean,width = net(((a-mu)/sd).clamp(-6.,6.),((b-mu)/sd).clamp(-6.,6.))
        out.append(torch.stack([.10*mean,.10*width.exp()],-1))
    pred = torch.stack(out)
    return torch.cat((pred.mean(0),pred.std(0)[...,:1]),-1).numpy()
