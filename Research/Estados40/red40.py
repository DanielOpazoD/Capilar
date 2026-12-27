"""Red de estados observables, deuda temporal y localización del cruce en la ventana."""
from functools import lru_cache
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
from banco40 import ROOT
from representacion40 import AXIS,optics
from fraccion38 import resample

SEEDS = (40117,40123,40151)
N = 72


class Block(nn.Module):
    def __init__(self,h,dilation):
        super().__init__()
        self.layers = nn.Sequential(nn.BatchNorm1d(h),nn.SiLU(),
            nn.Conv1d(h,h,3,padding=dilation,dilation=dilation),nn.BatchNorm1d(h),
            nn.SiLU(),nn.Conv1d(h,h,1))

    def forward(self,x):
        return x+self.layers(x)


class States(nn.Module):
    def __init__(self,width):
        super().__init__()
        h = 48
        self.register_buffer('axis',torch.tensor(AXIS))
        self.register_buffer('at',torch.arange(1,N+1,dtype=torch.float32)/N)
        self.stem = nn.Sequential(nn.Conv1d(2*width+1,h,1),Block(h,1),Block(h,2),Block(h,3))
        self.fuse = nn.Sequential(nn.Conv1d(4*h+1,h,1),Block(h,1),Block(h,4),
                                  Block(h,8),Block(h,4),Block(h,1),nn.BatchNorm1d(h),nn.SiLU())
        self.trace = nn.Conv1d(h,3,1)
        self.classify = nn.Sequential(nn.Linear(3*h+1,h),nn.SiLU(),nn.Dropout(.12),nn.Linear(h,4))

    def forward(self,x,m,end):
        # El reloj solo ve la forma de un prefijo ya cerrado, en tiempo relativo.
        def avg(x,w):
            return (x*w[:,None]).sum(2,keepdim=True)/w.sum(1)[:,None,None].clamp_min(1.)
        a = m.cumsum(1)
        early = m*(a<=8.)
        late = m*((a[:,-1:]-a)<8.)
        mid = m*((a[:,-1:]-a)<20.)
        u = x.transpose(1,2)
        diff = ((u-avg(u,late))*3.).clamp(-7.,7.)
        z = self.stem(torch.cat((u,diff,m[:,None]),1)*m[:,None])*m[:,None]
        g = torch.cat((z,z-avg(z,early),z-avg(z,late),z-avg(z,mid),
                       self.at[None,None].expand(len(z),1,-1)),1)
        y = self.fuse(g*m[:,None])*m[:,None]
        loc,raw,post = self.trace(y).unbind(1)
        # Solo el clasificador necesita saber a cuántos segundos equivale la ventana de cambio.
        state = self.classify(torch.cat((avg(y,early),avg(y,m),avg(y,late),
                                         end[:,None,None]/20.),1).squeeze(2))
        return state,loc,F.logsigmoid(raw),post


@lru_cache(len(SEEDS))
def network(seed):
    item = torch.load(ROOT/'pesos'/f'estado-{seed}.pt',weights_only=True,map_location='cpu')
    net = States(len(item['mu']))
    net.load_state_dict(item['state'])
    return net.eval(),item['mu'],item['sd']


@torch.inference_mode()
def infer(x):
    if not len(x):
        return []
    values = torch.from_numpy(optics(x))
    mask = torch.from_numpy(x[:,:,-1].copy())
    output = []
    for seed in SEEDS:
        net,mu,sd = network(seed)
        z = ((values-mu)/sd).clamp(-6.,6.)*mask[:,:,None]
        y,m,end = resample(z,mask,(mask*net.axis).amax(1),net.axis,net.at)
        state,loc,debt,post = net(y,m,end)
        p = loc.softmax(1)
        times = end[:,None]*net.at
        mean = (p*times).sum(1)
        sd_t = ((p*(times-mean[:,None])**2).sum(1)).sqrt()
        med = np.array([np.interp(.50,np.cumsum(a),b)-b[0]/2 for a,b in zip(p.numpy(),times.numpy())])
        output.append((state.softmax(1).numpy(),mean.numpy(),med,sd_t.numpy(),debt.numpy(),post.numpy()))
    states,means,medians,widths,logds,passes = [np.stack(a) for a in zip(*output,strict=True)]
    times = times.numpy()
    result = []
    for i,ok in enumerate(m.numpy()>.5):
        v = np.mean(states[:,i],0)
        t = times[i,ok]
        logd = np.median(logds[:,i][:,ok],axis=0)
        post = np.mean(passes[:,i][:,ok],axis=0)
        debt = np.exp(logd)
        near = t>=t[-1]-.5
        raw = (means[:,i]+medians[:,i])/2
        result.append(dict(active=float(v[0]),done=float(v[1]),stalled=float(v[2]),empty=float(v[3]),
                    low=float(states[:,i,1].min()),tt=float(np.mean(raw)),sd=float(np.std(raw)),
                    width=float(np.mean(widths[:,i])),debt=float(np.median(debt[near])),
                    passage=float(np.median(post[near])),fall=float(np.interp(t[-1]-2.,t,debt)-debt[-1])))
    return result
