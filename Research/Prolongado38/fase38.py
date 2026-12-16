"""Reloj de fase. Cada instante compara el color actual con fracciones de su propio pasado."""
from functools import lru_cache
import time
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
from observar38 import AXIS,ROOT
from entrenar38 import prepare
from fraccion38 import resample
from pasado37 import Left

SEEDS = (38231,38261)


class Phase(nn.Module):
    def __init__(self,dim):
        super().__init__()
        self.register_buffer('axis',torch.tensor(AXIS))
        # Índices relativos al instante de lectura, sin consultar el último cuadro.
        times = torch.tensor(AXIS[:,None]*np.array([.12,.25,.46,.66,.83,.94],dtype='f'))
        p = ((times-.25)*5.).clamp_min(0.)
        index = torch.minimum(p.floor().long(),torch.arange(len(AXIS))[:,None])
        right = torch.minimum(index+1,torch.arange(len(AXIS))[:,None])
        self.register_buffer('index',index.flatten())
        self.register_buffer('right',right.flatten())
        self.register_buffer('fraction',(p-index.float()).flatten()[None,:,None])
        self.register_buffer('present',(times>=.25).float().flatten()[None,:,None])
        self.stem = nn.Linear(dim,32)
        self.mix = nn.Linear(32*7,48)
        self.layers = nn.ModuleList(Left(48,k) for k in (1,2,4,8,4,1))
        self.head = nn.Sequential(nn.LayerNorm(48),nn.Linear(48,48),nn.SiLU(),nn.Linear(48,3))

    def forward(self,x,m):
        z = self.stem(x)*m[:,:,None]
        a = z.index_select(1,self.index)
        b = z.index_select(1,self.right)
        w = m.index_select(1,self.index)[:,:,None]*(1.-self.fraction)
        v = m.index_select(1,self.right)[:,:,None]*self.fraction
        hist = (w*a+v*b)/(w+v).clamp_min(.5)
        hist = hist.view(len(m),len(AXIS),6,32)
        ok = ((w+v)>=.5)*self.present
        delta = (z[:,:,None]-hist)*ok.view(len(m),len(AXIS),6,1)
        y = self.mix(torch.cat([z,delta.flatten(2)*3.],2)).transpose(1,2)*m[:,None]
        for layer in self.layers:
            y = layer(y,m[:,None])
        g = self.head(y.transpose(1,2))
        return g[:,:,0], F.logsigmoid(g[:,:,1]), g[:,:,2]


def loss(net,x,m,t,d,s):
    phi,logd,stage = net(x,m)
    elapsed = net.axis[None]/s[:,None]
    phase = (elapsed/t[:,None]).log()
    mask = (elapsed>1.05)*m
    after = mask*(phase>=0.)
    value = elapsed*(-phi).clamp(-3.,.65).exp()
    def avg(v,w):
        return (v*w).sum()/w.sum().clamp_min(1.)
    def hub(v,target,beta=.3):
        return F.smooth_l1_loss(v,target,beta=beta,reduction='none')
    # La fase es cero en T90. Se supervisan también instantes antes de cruzar.
    fit = hub(phi,phase,.055)*3.5+hub(logd,d.clamp(.001,1.).log())*.56
    stage_loss = F.binary_cross_entropy_with_logits(stage,(phase/.023).sigmoid(),reduction='none')
    central = torch.exp(-.5*(phase/.35)**2)
    exact = avg(hub(value,t[:,None].expand_as(value)),after*(1.+central))
    stable = avg(hub(value[:,12:],value[:,:-12]),after[:,12:]*after[:,:-12])
    return avg(fit+stage_loss,mask*(.22+central))+.58*exact+.17*stable


def train(arrays,mu,sd,size,seed,device,epochs=26):
    dest = ROOT/'pesos'/f'fase-{seed}.pt'
    if dest.exists():
        return
    rng = np.random.default_rng(seed)
    torch.manual_seed(seed)
    z,m,d,t = arrays
    net = Phase(len(mu)).to(device)
    opt = torch.optim.AdamW(net.parameters(),lr=.0028,weight_decay=.013)
    schedule = torch.optim.lr_scheduler.CosineAnnealingLR(opt,epochs,eta_min=.00012)
    start = time.monotonic()
    for e in range(epochs):
        ids = np.r_[np.arange(len(z)),np.tile(np.arange(len(z)-size,len(z)),3)]
        rng.shuffle(ids)
        for j in range(0,len(ids),176):
            idx = torch.as_tensor(ids[j:j+176],device=device)
            stretch = rng.uniform(.72,1.88,len(idx))
            stretch[rng.random(len(idx))<.35] = 1.
            s = torch.tensor(stretch,dtype=torch.float32,device=device)
            inp = torch.cat([z[idx],d[idx,:,None]],2)
            # Reproducción a varias velocidades. El modelo no recibe el factor.
            p = ((net.axis[None]/s[:,None]-.25)*5.)
            p = p.round().where((p-p.round()).abs()<.0001,p)
            ix = p.floor().long().clamp(0,len(AXIS)-2)
            rows = torch.arange(len(s),device=device)[:,None]
            v = (p-ix.float()).clamp(0.,1.)
            mask = m[idx]
            a = mask[rows,ix]*(1.-v)
            b = mask[rows,ix+1]*v
            ok = ((a+b>.65)&(p>=0.)&(p<=len(AXIS)-1)).float()
            src = (inp[rows,ix]*a[:,:,None]+inp[rows,ix+1]*b[:,:,None])/(a+b).clamp_min(.65)[:,:,None]
            x = src[:,:,:-1]
            x = (x*(1.+.03*torch.randn_like(x[:,:1]))+.009*torch.randn_like(x))*ok[:,:,None]
            opt.zero_grad(set_to_none=True)
            error = loss(net,x,ok,t[idx],src[:,:,-1],s)
            error.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(),2.)
            opt.step()
        schedule.step()
        if e%5==0 or e==epochs-1:
            print(seed,e+1,float(error.detach()),round(time.monotonic()-start,1),flush=True)
    if not torch.isfinite(error).item():
        raise ValueError('Pérdida no finita')
    torch.save(dict(seed=seed,mu=mu,sd=sd,state=net.cpu().state_dict()),dest.with_suffix('.part'))
    dest.with_suffix('.part').replace(dest)


@lru_cache(2)
def network(seed):
    obj = torch.load(ROOT/'pesos'/f'fase-{seed}.pt',map_location='cpu',weights_only=True)
    model = Phase(len(obj['mu']))
    model.load_state_dict(obj['state'])
    return model.eval(),obj['mu'],obj['sd']


if __name__=='__main__':
    torch.set_num_threads(2)
    (ROOT/'pesos').mkdir(exist_ok=True)
    dev = 'mps' if torch.backends.mps.is_available() else 'cpu'
    data = prepare(dev)
    for current in SEEDS:
        train(*data,current,dev)
