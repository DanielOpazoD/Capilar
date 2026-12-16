"""Un reloj sin una cota de segundos aprendida. Localización en la fracción de la curva visible."""
from functools import lru_cache
import torch
from torch import nn
from torch.nn import functional as F
from red33 import Layer
from observar38 import ROOT,AXIS

SEEDS = (38107,38119,38149)
N = 96


def resample(signal,mask,limit,axis,locations):
    # Situar el último punto en el último cuadro realmente disponible.
    valid = mask*(axis[None]<=limit[:,None]+1.e-5)
    end = (axis[None]*valid).amax(1)
    at = end[:,None]*locations[None]
    p = ((at-.25)*5.).clamp(0.,len(AXIS)-1.)
    i = p.floor().long().clamp(0,len(AXIS)-2)
    j = torch.arange(len(mask),device=signal.device)[:,None]
    w = p-i.float()
    a,b = valid[j,i]*(1.-w),valid[j,i+1]*w
    m = ((a+b>=.50)&(at>=.24999)).float()
    v = (signal[j,i]*a[:,:,None]+signal[j,i+1]*b[:,:,None])/(a+b).clamp_min(.50)[:,:,None]
    return v*m[:,:,None],m,end


class Clock(nn.Module):
    def __init__(self,dim):
        super().__init__()
        h = 48
        self.register_buffer('axis',torch.tensor(AXIS))
        self.register_buffer('fraction',torch.arange(1,N+1,dtype=torch.float32)/N)
        self.enc = nn.Sequential(nn.Conv1d(2*dim+1,h,1),nn.BatchNorm1d(h),nn.SiLU(),
                                 Layer(h,1),Layer(h,2),Layer(h,4))
        self.rel = nn.Sequential(nn.Conv1d(3*h,h,1),nn.BatchNorm1d(h),nn.SiLU(),
                                 Layer(h,1),Layer(h,4),Layer(h,8),Layer(h,3),Layer(h,1))
        self.loc = nn.Conv1d(h,3,1)
        self.future = nn.Sequential(nn.Linear(3*h,h),nn.SiLU(),nn.Linear(h,1))

    def forward(self,z,m):
        def mean(x,w):
            return (x*w[:,:,None]).sum(1)/w.sum(1,keepdim=True).clamp_min(1.)
        early = m*(m.cumsum(1)<=7.)
        late = m*((m.sum(1,keepdim=True)-m.cumsum(1))<8.)
        # El nivel final es una observación de contraste, no una meseta impuesta.
        diff = ((z-mean(z,late)[:,None])*4.).clamp(-6.,6.)
        u = torch.cat([z,diff,m[:,:,None]],2)*m[:,:,None]
        v = self.enc(u.transpose(1,2))
        ctx = [mean(v.transpose(1,2),w)[:,:,None].expand_as(v) for w in (early,late)]
        y = v+self.rel(torch.cat([v,*ctx],1))
        h = self.loc(y)
        f = self.future(torch.cat([mean(y.transpose(1,2),w) for w in (early,m,late)],1))
        return h[:,0]-80.*(1.-m), h[:,1], F.logsigmoid(h[:,2]), f[:,0]


def loss(net,x,m,truth,end,t):
    logits,state,debt,future = net(x,m)
    seconds = end[:,None]*net.fraction[None]
    distance = seconds-t[:,None]
    observed = (end>=t).float()
    def avg(v,w):
        return (v*w).sum()/w.sum().clamp_min(1.)
    def hub(a,b):
        return F.smooth_l1_loss(a,b,beta=.30,reduction='none')
    ce = F.binary_cross_entropy_with_logits
    # Cuando falta el cruce solo se enseña el estado visible y el evento futuro.
    center = (seconds*logits.softmax(1)).sum(1)
    kernel = (-.5*(distance/.25)**2-80.*(1.-m)).softmax(1)
    exact = -(kernel*logits.log_softmax(1)).sum(1)
    fit = avg(exact+.82*hub(center,t),observed)
    status = ce(future,1.-observed)
    weight = m*(.30+1.6*torch.exp(-.5*(distance/1.4)**2))
    phase = ce(state,(distance/.23).sigmoid(),reduction='none')
    optical = hub(debt,truth.clamp(.002,1.).log())
    # Dos longitudes diferentes de un mismo video. La posición en segundos se conserva.
    a,b = center.chunk(2)
    stable = avg(hub(a,b),observed.reshape(2,-1).prod(0))
    return .65*fit+.65*status+avg(phase+.70*optical,weight)+.31*stable


@lru_cache(4)
def network(seed):
    obj = torch.load(ROOT/'pesos'/f'fraccion-{seed}.pt',map_location='cpu',weights_only=True)
    model = Clock(len(obj['mu']))
    model.load_state_dict(obj['state'])
    return model.eval(),obj['mu'],obj['sd']
