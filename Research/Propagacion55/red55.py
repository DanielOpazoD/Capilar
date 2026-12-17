"""Distribución de T90 según el prefijo visible y estimación separada de cruce."""
from functools import lru_cache
from hashlib import sha256
import numpy as np
import torch
from torch import nn
from banco55 import ROOT,HERE
from campo55 import BASE,TOTAL,STEPS

class Clock(nn.Module):
    def __init__(self,n):
        super().__init__()
        self.local = nn.Sequential(nn.Linear(n,32),nn.SiLU(),nn.Linear(32,16),nn.SiLU())
        self.combine = nn.Sequential(nn.Flatten(),nn.Dropout(.13),nn.Linear(STEPS*16,96),nn.LayerNorm(96),
                nn.SiLU(),nn.Dropout(.13),nn.Linear(96,64),nn.SiLU())
        self.logits = nn.Linear(64,STEPS+3)
        self.revise = nn.Sequential(nn.Linear(16+4,16),nn.SiLU(),nn.Linear(16,1))
        self.mode = nn.Linear(64,4)
    def forward(self,x):
        patches = self.local(x)
        context = self.combine(patches)
        predictions = self.logits(context)
        across = self.mode(context)[:,None,:].expand(-1,STEPS,-1)
        timing = self.revise(torch.cat((patches,across),2)).squeeze(2)
        return predictions[:,:STEPS]+timing,predictions[:,STEPS:]

def standard(x,stats):
    n = stats['mu'].shape[0]
    return torch.from_numpy(((x[:,:,:n]-stats['mu'])/stats['sd']).clip(-5.,5.))

@lru_cache(None)
def load(name):
    h,f = (HERE/(name+'.sha256')).read_text().split()
    if f!=name+'.npz' or sha256((ROOT/f).read_bytes()).hexdigest()!=h:
        raise ValueError('Los pesos no corresponden al lector de propagación.')
    with np.load(ROOT/f,allow_pickle=False) as arch:
        p = dict(arch)
    models = []
    for i in range(int(p['count'].item())):
        if name in ('onda','curva'):
            from dinamica55 import Phase
            net = Phase(len(p['mu']))
        else:
            net = Clock(len(p['mu']))
        net.load_state_dict({k:torch.tensor(p[str(i)+k]) for k in net.state_dict()})
        models.append(net.eval())
    return p,models

@torch.no_grad()
def predict(x,name='espacio'):
    p,nets = load(name)
    inputs = standard(x,p)
    y,aux = [torch.stack(v).numpy() for v in zip(*[(q.softmax(1),f.sigmoid()) for q,f,*_ in
                      [net(inputs) for net in nets]])]
    post = y.mean(axis=0)
    def quantile(q):
        cdf = q.cumsum(1)-.5*q
        return np.asarray([np.interp(.50,f,t) for f,t in zip(cdf,x[:,:,0])])
    t = quantile(post)
    spread = np.std([quantile(q) for q in y],axis=0)
    error = abs(x[:,:,0]-t[:,None])
    expect = (post*error).sum(1)
    hit = (post*np.clip((.61-error)/.22,0.,1.)).sum(1)
    a = aux.mean(0)
    return [dict(time=float(u),visible=float(v[0]),resume=float(v[1]),glare=float(v[2]),
               mad=float(w),hit=float(s),dispersion=float(d)) for u,v,w,s,d in zip(t,a,expect,hit,spread)]
