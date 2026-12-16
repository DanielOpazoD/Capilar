"""Reloj de prefijo. La masa posterior al último instante es una salida posible."""
from functools import lru_cache
import torch
from torch import nn
from torch.nn import functional as F
from red33 import Layer
from campos35 import AXIS
from observar36 import ROOT

SEEDS=(36107,36113,36131)


class Clock(nn.Module):
    def __init__(self,dim):
        super().__init__()
        h=48
        self.local=nn.Sequential(nn.Conv1d(dim,h,1),nn.BatchNorm1d(h),nn.SiLU(),
                                 Layer(h,1),Layer(h,2),Layer(h,4))
        self.temporal=nn.Sequential(nn.Conv1d(4*h+2,h,1),nn.BatchNorm1d(h),nn.SiLU(),
                                    Layer(h,1),Layer(h,4),Layer(h,8),Layer(h,2),Layer(h,1))
        self.read=nn.Conv1d(h,3,1)
        self.scores=nn.Sequential(nn.Linear(h*4,64),nn.SiLU(),nn.Linear(64,3))
        self.register_buffer('axis',torch.tensor(AXIS))

    def forward(self,x,m):
        h=self.local(x.transpose(1,2))
        def pool(y,w):
            return (y*w[:,None]).sum(2)/w.sum(1,keepdim=True).clamp_min(1.)
        last=(m*self.axis).amax(1,keepdim=True)
        masks=[m*(self.axis<=1.65),m*((self.axis>=1.65)&(self.axis<=5.65)),m*(self.axis>last-1.65)]
        ctx=[pool(h,w)[:,:,None].expand_as(h) for w in masks]
        y=h+self.temporal(torch.cat([h,*ctx,m[:,None],self.axis[None,None].expand_as(m[:,None])/10],1))
        g=self.scores(torch.cat([pool(y,w) for w in [*masks,m]],1))
        # Se admite masa para cruces futuros incluso si el archivo acaba pronto.
        out=self.read(y)
        return out[:,0,:66],F.logsigmoid(out[:,1]),out[:,2],g


def loss(out,m,t,d,axis):
    hist,logd,state,g=out
    pos=(t>0).float()
    last=(axis*m).amax(1)
    tt=axis[:hist.shape[1]]
    obs=(t<=last).float()
    # Si se corta antes de T90 solo enseñar que el final es posterior.
    logp=hist.log_softmax(1)
    target=(-.5*((tt-t[:,None])/.23)**2).softmax(1)
    exact=-(logp*target).sum(1)
    future=-torch.logsumexp(logp-80.*(tt<=last[:,None]),1)
    value=logp.exp()@tt
    err=F.smooth_l1_loss(value,t,reduction='none',beta=.32)
    loc=obs*(exact+.48*err)+(1.-obs)*future
    def average(z):
        return (z*m).sum(1)/m.sum(1).clamp_min(1.)
    bce=F.binary_cross_entropy_with_logits
    phase=average(bce(state,((t[:,None]-axis)/.2).sigmoid(),reduction='none'))
    ref=d.clamp(.0025,1.).log()
    residual=F.smooth_l1_loss(logd,ref,reduction='none',beta=.25)
    curve=average(residual*(.35+1.7*(-.5*((ref+2.302585)/.75)**2).exp()))
    complete=(d.gather(1,(axis[None]*m).argmax(1,keepdim=True))[:,0]<=.01).float()
    status=bce(g[:,1],obs,reduction='none')+.55*bce(g[:,2],complete,reduction='none')
    total=.4*loc+1.15*phase+.62*curve+.6*status
    # Dos observaciones de una misma maniobra. Penalizar deriva solo tras el cruce.
    a,b=value.chunk(2)
    pair=(pos*obs).reshape(2,-1).prod(0)
    stable=F.smooth_l1_loss(a,b,reduction='none',beta=.35)
    return (pos*total).sum()/pos.sum().clamp_min(1.)+1.2*bce(g[:,0],pos)+.28*(pair*stable).mean()


@lru_cache(4)
def network(seed):
    v=torch.load(ROOT/'pesos'/f'prefijo-{seed}.pt',map_location='cpu',weights_only=True)
    model=Clock(len(v['mu']))
    model.load_state_dict(v['state'])
    return model.eval(),v['mu'],v['sd']
