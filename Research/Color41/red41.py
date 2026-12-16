"""Pronóstico de color recuperado y estimación del paso por el 90 % con un solo prefijo."""
from functools import lru_cache
from hashlib import sha256
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
from cromatico41 import color
from banco41 import ROOT
from representacion40 import AXIS,optics
from red40 import Block
from fraccion38 import resample

SEEDS = (41121,41137,41149)
N = 88


class Endpoint(nn.Module):
    def __init__(self,channels=80):
        super().__init__()
        self.register_buffer('axis',torch.tensor(AXIS))
        self.register_buffer('at',torch.arange(1,N+1,dtype=torch.float32)/N)
        # Las nueve primeras entradas de optics son falange próxima y distal y fondo.
        self.blind = nn.Sequential(nn.Linear(9,40),nn.SiLU(),nn.Linear(40,40),nn.SiLU(),nn.Linear(40,2))
        h = 48
        self.stem = nn.Sequential(nn.Conv1d(channels*2+3,h,1),Block(h,1),Block(h,2),Block(h,4))
        self.encode = nn.Sequential(nn.Conv1d(4*h+1,h,1),Block(h,1),Block(h,3),Block(h,6),
                                   Block(h,10),Block(h,4),Block(h,1),nn.BatchNorm1d(h),nn.SiLU())
        self.photo = nn.Conv1d(h,4,1)
        self.refine = nn.Sequential(nn.Conv1d(h+4,h,1),Block(h,3),Block(h,1),nn.BatchNorm1d(h),nn.SiLU())
        self.cross = nn.Conv1d(h,1,1)
        self.summary = nn.Sequential(nn.Linear(3*h,64),nn.SiLU(),nn.Dropout(.12),nn.Linear(64,7))

    def forward(self,x,m):
        def avg(a,w):
            return (a*w[:,None]).sum(2,keepdim=True)/w.sum(1)[:,None,None].clamp_min(1.)
        count = m.cumsum(1)
        early = m*(count<=9.)
        late = m*((count[:,-1:]-count)<7.)
        recent = m*((count[:,-1:]-count)<20.)
        spatial = self.blind(x[:,:,:9])
        # No permitir que la tarea temporal altere el predictor espacial.
        u = x.transpose(1,2)
        d = ((u-avg(u,late))*2.5).clamp(-6.,6.)
        feat = torch.cat((u,d,spatial.detach().transpose(1,2),m[:,None]),1)
        f = self.stem(feat*m[:,None])*m[:,None]
        z = torch.cat((f,f-avg(f,early),f-avg(f,recent),f-avg(f,late),
                       self.at[None,None].expand(len(f),1,-1)),1)
        h = self.encode(z*m[:,None])*m[:,None]
        local = self.photo(h)
        gap,logscale,raw,passed = local.unbind(1)
        g = self.refine(torch.cat((h,local),1)*m[:,None])*m[:,None]
        loc = self.cross(g).squeeze(1).masked_fill(m<.5,-90.)
        out = self.summary(torch.cat((avg(g,early),avg(g,m),avg(g,late)),1).squeeze(2))
        # El segundo reloj admite un cruce fuera de la ventana. No se recorta al último cuadro.
        ratio = 1.7*out[:,3].sigmoid()+.015
        return (spatial,gap,logscale,F.logsigmoid(raw),passed,loc,ratio,
                out[:,4].clamp(-5.,1.),out[:,:3],out[:,5:])


def hashes():
    return {str(i):sha256((ROOT/'pesos'/f'color-{i}.pt').read_bytes()).hexdigest() for i in SEEDS}


@lru_cache(len(SEEDS))
def model(seed):
    a = torch.load(ROOT/'pesos'/f'color-{seed}.pt',map_location='cpu',weights_only=True)
    net = Endpoint()
    net.load_state_dict(a['state'])
    return net.eval(),a['mu'],a['sd']


@torch.inference_mode()
def predict(z,mask,seeds=SEEDS):
    features = torch.from_numpy(z)
    valid = torch.from_numpy(mask.copy())
    results = []
    for seed in seeds:
        net,mu,sd = model(seed)
        last = (net.axis*valid).amax(1)
        a = ((features-mu)/sd).clamp(-6.,6.)*valid[:,:,None]
        x,m,end = resample(a,valid,last,net.axis,net.at)
        spatial,gap,sig,ld,past,loc,ratio,logwidth,stage,_ = net(x,m)
        times = end[:,None]*net.at
        density = loc.softmax(1)
        center = (density*times).sum(1)
        variance = (density*(times-center[:,None]).square()).sum(1)
        # Los cuantiles de la localización y el tiempo relativo son diagnósticos diferentes.
        median = np.array([np.interp(.5,np.cumsum(p),t) for p,t in zip(density.numpy(),times.numpy())])
        at_end = m*(times>=end[:,None]-.8)
        def recent(s):
            return (s*at_end).sum(1)/at_end.sum(1).clamp_min(1.)
        results.append(np.column_stack((recent(spatial[:,:,0])*.05,recent(gap)*.10,
                       recent(sig.clamp(-5.,1.).exp())*.10,recent(ld.exp()),recent(past.sigmoid()),
                       center,median,variance.sqrt(),ratio*end,logwidth.exp()*end,stage.softmax(1))))
    return np.stack(results)


def infer(x,seeds=SEEDS):
    if not len(x):
        return []
    return prepared(optics(x),x[:,:,-1].copy(),color(x),seeds)


def prepared(z,mask,signal,seeds=SEEDS):
    predictions = predict(z,mask,seeds)
    out = []
    for i,valid in enumerate(mask>.5):
        a = predictions[:,i]
        mean = a.mean(0)
        observed = float(np.median(signal[i,valid][-5:]))
        shaft = float(np.median((z[i,valid,1]-z[i,valid,0])[-5:]))
        delta = a[:,1]
        timing = .25*a[:,5]+.25*a[:,6]+.50*a[:,8]
        r = dict(spatial=shaft+mean[0],gap=mean[1],observed=observed,limit=observed-mean[1],
                 optical_sd=max(.0025,np.hypot(delta.std(),mean[2])),debt=mean[3],passed=mean[4],
                 loc=mean[5],median=mean[6],loc_sd=mean[7],relative=mean[8],rel_sd=mean[9],
                 ongoing=mean[10],done=mean[11],absent=mean[12],low=a[:,11].min(),
                 t=timing.mean(),sd=timing.std(),end=AXIS[valid][-1])
        if not all(np.isfinite(v) for v in r.values()):
            raise ValueError('Predicción no finita')
        out.append({k:float(v) for k,v in r.items()})
    return out
