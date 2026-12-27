"""Reloj de fase. Aprender simultáneamente el instante y la progresión observada."""
from hashlib import sha256
from functools import lru_cache
import sys,time
import torch
from torch import nn
from torch.nn import functional as F
import numpy as np
from entrenar55 import material,SOURCES
from red55 import HERE,ROOT,standard,BASE,TOTAL

class Phase(nn.Module):
    def __init__(self,n):
        super().__init__()
        self.start = nn.Linear(n,24)
        self.ops = nn.ModuleList(nn.Sequential(nn.Linear(72,24),nn.SiLU(),nn.Dropout(.065),
                                     nn.Linear(24,24)) for _ in range(4))
        self.out = nn.Linear(24,3)
        self.head = nn.Sequential(nn.Linear(24,6),nn.Flatten(),nn.Linear(276,72),nn.SiLU(),
                        nn.Dropout(.11),nn.Linear(72,49))
    def forward(self,x):
        a = self.start(x)
        for step,layer in zip([1,2,4,8],self.ops):
            left = torch.cat([a[:,:1].expand(-1,step,-1),a[:,:-step]],1)
            right = torch.cat([a[:,step:],a[:,-1:].expand(-1,step,-1)],1)
            a = F.silu(a+layer(torch.cat([left,a,right],2)))
        u,v = self.out(a),self.head(a)
        return u[:,:,0]+v[:,:46],v[:,46:],u[:,:,1:]

def train(name,index):
    torch.set_num_threads(1)
    start = time.monotonic()
    torch.manual_seed(55220+index)
    a,y = material((*SOURCES,'desarrollo'))
    n = TOTAL if name=='onda' else BASE
    # Mismo muestreo en ambos brazos. No duplicar el peso de manos con más visitas.
    use = (y[:,4]>.53)|(torch.rand(len(y),generator=torch.Generator().manual_seed(55164))<.30)
    a,y = a[use.numpy(),:,:n],y[use]
    flat = a.reshape(-1,n)
    p = dict(mu=flat.mean(0,dtype=float).astype('f'),sd=flat.std(0,dtype=float).clip(.002).astype('f'))
    x = standard(a,p)
    t = torch.tensor(a[:,:,0])
    gap = t-y[:,:1]
    mark = (gap*7.).sigmoid()*y[:,1:2]
    target = (-.5*(gap/[.24,.31,.21][index]).square()).softmax(1)
    model = Phase(n)
    optim = torch.optim.AdamW(model.parameters(),lr=.0029,weight_decay=.038)
    epochs = (20,22,18)[index]
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(optim,epochs)
    print(name,index,len(t),flush=True)
    for ep in range(epochs):
        for ix in torch.randperm(len(t)).split(192):
            b = y[ix]
            q,s,v = model(x[ix])
            truth = target[ix]
            ce = F.cross_entropy(q,truth,reduction='none')
            distance = (q.softmax(1).cumsum(1)-truth.cumsum(1)).square().sum(1)
            phase = F.binary_cross_entropy_with_logits(v[:,:,0],mark[ix],reduction='none').mean(1)
            remaining = F.smooth_l1_loss(v[:,:,1],(gap[ix]/2).clip(-1.,1.),beta=.18,reduction='none').mean(1)
            aux = F.binary_cross_entropy_with_logits(s,b[:,1:4],reduction='none')
            weight = b[:,1]*(1.+[.45,.90,.20][index]*b[:,2])
            loss = weight*(ce+.5*distance+1.3*remaining)+1.05*phase+1.2*aux[:,0]+.50*aux[:,1]+.20*aux[:,2]
            optim.zero_grad(set_to_none=True)
            loss.mean().backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(),1.4)
            optim.step()
        sched.step()
        if ep in (0,3,9,epochs-1):
            print(ep,round(time.monotonic()-start,2),flush=True)
    p.update({k:v.detach().numpy() for k,v in model.state_dict().items()})
    np.savez(ROOT/f'{name}-{index}.npz',**p)

def pack(name,count):
    weights = dict(count=count)
    for i in range(count):
        with np.load(ROOT/f'{name}-{i}.npz') as f:
            for k,v in f.items():
                if k in ('mu','sd'):
                    assert i==0 or np.array_equal(weights[k],v)
                    weights[k] = v
                else:
                    weights[str(i)+k] = v
    dest = ROOT/f'{name}.npz'
    np.savez_compressed(dest,**weights)
    (HERE/(name+'.sha256')).write_text(sha256(dest.read_bytes()).hexdigest()+'  '+dest.name+'\n')

if __name__=='__main__':
    if sys.argv[1]=='pack':
        for name in ('onda','curva'):
            pack(name,int(sys.argv[2]))
    else:
        train(sys.argv[1],int(sys.argv[2]))
