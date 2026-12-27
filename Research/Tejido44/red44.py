"""Reloj de ventana breve y verificador independiente del retorno al reposo."""
from functools import lru_cache
from hashlib import sha256
import numpy as np
import torch
from torch import nn
from banco44 import ROOT

SEEDS = (4413,4439,4471)


class Clock(nn.Module):
    def __init__(self,channels):
        super().__init__()
        self.project = nn.Sequential(nn.Linear(channels,64),nn.SiLU(),nn.Linear(64,48))
        self.encoder = nn.Sequential(nn.Conv1d(97,64,5,padding=2),nn.SiLU(),
            nn.Conv1d(64,64,5,padding=4,dilation=2),nn.SiLU(),
            nn.Conv1d(64,48,5,padding=8,dilation=4),nn.SiLU())
        self.curve = nn.Conv1d(48,2,1)
        self.pool = nn.Sequential(nn.Conv1d(48,12,1),nn.AvgPool1d(4),nn.Flatten())
        self.decision = nn.Sequential(nn.Linear(12*19+96,96),nn.SiLU(),nn.Dropout(.20),nn.Linear(96,6))

    def forward(self,x,m):
        def avg(f,v):
            return (f*v[:,None]).sum(2)/v.sum(1,keepdim=True).clamp_min(1.)
        n = m.cumsum(1)
        late = m*((n[:,-1:]-n)<7.)
        f = self.project(x).transpose(1,2)
        g = torch.cat((f,f-avg(f,late)[:,:,None],m[:,None]),1)
        h = self.encoder(g*m[:,None])*m[:,None]
        d,c = self.curve(h).unbind(1)
        y = self.decision(torch.cat((self.pool(h),avg(h,m),avg(h,late)),1))
        return 2.6+1.5*y[:,0],y[:,1].clamp(-2.,1.),y[:,2:5],y[:,5],d-2.,c


class Rest(nn.Module):
    def __init__(self,channels):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(channels,96),nn.SiLU(),nn.Linear(96,80),nn.SiLU(),
                                 nn.Dropout(.08),nn.Linear(80,48),nn.SiLU(),nn.Linear(48,3))

    def forward(self,x):
        v = self.net(x)
        return v[:,0]-2.,v[:,1].clamp(-3.,1.),v[:,2]


def path(kind,seed):
    return ROOT/'pesos'/f'{kind}-{seed}.pt'


def hashes():
    return {f'{k}-{s}':sha256(path(k,s).read_bytes()).hexdigest() for s in SEEDS for k in ('reloj','veto')}


@lru_cache(None)
def model(kind,seed):
    z = torch.load(path(kind,seed),map_location='cpu',weights_only=True)
    cls = Clock if kind=='reloj' else Rest
    net = cls(z['avg'].numel())
    net.load_state_dict(z['state'])
    return net.eval(),z['avg'],z['sd']


@torch.inference_mode()
def check(values):
    # Solo interesa si la evidencia óptica contradice un retorno suficiente.
    stats = []
    for seed in SEEDS:
        net,mu,sd = model('veto',seed)
        d,s,p = net(((torch.as_tensor(values)-mu)/sd).clamp(-6.,6.))
        stats.append(torch.stack(((d.clamp(-6.,0.).exp()-.015).clamp_min(0.),p.sigmoid(),s.exp()),1))
    return torch.stack(stats).mean(0).numpy()


@torch.inference_mode()
def infer(x,mask):
    x,m = torch.as_tensor(x),torch.as_tensor(mask)
    outputs = []
    for seed in SEEDS:
        net,mu,sd = model('reloj',seed)
        t,w,g,ok,d,c = net(((x-mu)/sd).clamp(-6.,6.),m)
        outputs.append(torch.cat((t[:,None],w.exp()[:,None],g.softmax(1),ok.sigmoid()[:,None],
                     (d.clamp(-6.,0.).exp()-.015).clamp_min(0.),c.sigmoid()),1))
    return torch.stack(outputs).numpy()
