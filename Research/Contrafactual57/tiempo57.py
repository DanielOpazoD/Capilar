"""Dos relojes de igual arquitectura, entrenados sobre trayectorias reconstruidas o medidas."""
import sys,time
import torch
import numpy as np
from torch import nn
from torch.nn import functional as F
from banco57 import ROOT,prior,pool_init,verify
from objetivos56 import SETS
from reconstruir57 import standard,tensor,pack,models
from luz49 import join

class Timer(nn.Module):
    def __init__(self,n):
        super().__init__()
        self.start = nn.Linear(n,24)
        self.op = nn.ModuleList(nn.Sequential(nn.Linear(72,24),nn.SiLU(),nn.Dropout(.045),
              nn.Linear(24,24)) for i in range(4))
        self.out = nn.Linear(24,3)
        self.head = nn.Sequential(nn.Linear(24,7),nn.Flatten(),nn.Dropout(.09),
                nn.Linear(322,80),nn.SiLU(),nn.Dropout(.10),nn.Linear(80,50))
    def forward(self,x):
        a = self.start(x)
        for k,layer in zip((1,2,4,8),self.op):
            a = F.silu(a+layer(join(a,k)))
        p,u = self.out(a),self.head(a)
        return u[:,:46]+p[:,:,0],u[:,46:],p[:,:,1:]

def material(name):
    seen = set()
    obs,labels,shape = [],[],[]
    for k in SETS:
        obs.append(np.load(ROOT/f'{name}-{k}.npy'))
        with np.load(prior.ROOT/f'etiquetas-{k}.npz') as d:
            assert not set(d['hand'])&seen and np.max(d['hand'])<1560001
            seen.update(d['hand'])
            labels.append(d['y'])
            shape.append(d['signals'][:,:,0])
    return np.concatenate(obs),torch.from_numpy(np.concatenate(labels)),torch.from_numpy(np.concatenate(shape))

def train(name,index):
    verify()
    pool_init()
    start = time.monotonic()
    torch.manual_seed(57321+index)
    f,y,s = material(name)
    # Misma submuestra y orden de presentación en la ablación.
    rng = torch.Generator().manual_seed(57710+index)
    mask = (y[:,1]>0.)|(torch.rand(len(y),generator=rng)<.64)
    f,y,s = f[mask.numpy()],y[mask],s[mask]
    param = standard(f)
    x = tensor(f,param)
    t = torch.from_numpy(f[:,:,0])
    gap = t-y[:,:1]
    target = (-.5*(gap/[.225,.29][index]).square()).softmax(1)
    crossing = torch.sigmoid(6.*gap)*y[:,1:2]
    label = y[:,[1,2,3,7]]
    net = Timer(x.shape[2])
    count = [18,20][index]
    opt = torch.optim.AdamW(net.parameters(),lr=.0033,weight_decay=.042)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt,count)
    print(name,index,len(y),int(y[:,1].sum()),flush=True)
    for epoch in range(count):
        for j in torch.randperm(len(y),generator=rng).split(224):
            pred,cls,h = net(x[j])
            b = y[j]
            cross = F.cross_entropy(pred,target[j],reduction='none')
            distance = (pred.softmax(1).cumsum(1)-target[j].cumsum(1)).square().sum(1)
            aux = F.binary_cross_entropy_with_logits(cls,label[j],reduction='none')
            phase = F.binary_cross_entropy_with_logits(h[:,:,0],crossing[j],reduction='none').mean(1)
            debt = F.smooth_l1_loss(h[:,:,1].sigmoid(),s[j],beta=.05,reduction='none').mean(1)
            weight = b[:,6].sqrt()*(1.+.30*b[:,3])
            loss = b[:,1]*(1.+.58*b[:,2])*(cross+.55*distance)+1.25*aux[:,0]+.45*aux[:,1]
            loss += .12*aux[:,2]+.66*aux[:,3]*(1.+b[:,7])+1.05*phase+4.*b[:,4]*debt
            opt.zero_grad(set_to_none=True)
            (loss*weight).mean().backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(),1.6)
            opt.step()
        sched.step()
        if epoch%4==0 or epoch+1==count:
            print(name,index,epoch,round(time.monotonic()-start,1),flush=True)
    param.update({k:v.detach().numpy() for k,v in net.state_dict().items()})
    np.savez(ROOT/f'{name}-{index}.npz',**param)

@torch.no_grad()
def predict(x,name,curve=False):
    p,nets = models(name)
    inputs = [tensor(x,dict(mu=p[str(i)+"mu"],sd=p[str(i)+"sd"])) for i in range(len(nets))]
    post,cls,phase = [torch.stack(q).numpy() for q in zip(*[(s.softmax(1),v.sigmoid(),c.sigmoid())
                               for s,v,c in [net(inp) for net,inp in zip(nets,inputs,strict=True)]])]
    avg = post.mean(0)
    t = x[:,:,0]
    def quantile(v,q):
        return np.array([np.interp(q,w,r) for w,r in zip(v.cumsum(1)-.5*v,t)])
    mid = quantile(avg,.5)
    dist = abs(t-mid[:,None])
    stats = np.c_[mid,cls.mean(0),(avg*dist).sum(1),(avg*((.6-dist)/.2).clip(0.,1.)).sum(1),
         np.std([quantile(u,.5) for u in post],0),quantile(avg,.1),quantile(avg,.9)]
    names = ['time','visible','resume','glare','null','mad','hit','sd','q10','q90']
    out = []
    for a,g in zip(stats,phase.mean(0)):
        r = dict(zip(names,a.tolist(),strict=True))
        end,debt = g.T
        r.update(remaining=float(debt[-3:].mean()),amplitude=float(debt[:3].mean()-debt[-3:].mean()),
                 final=float(end[-2:].mean()),recent=float(debt[-8:-4].mean()-debt[-3:].mean()))
        if curve:
            r.update(debt=debt.tolist(),crossing=end.tolist())
        out.append(r)
    return out

if __name__=='__main__':
    if sys.argv[1]=='pack':
        for name in ('tejido','observado'):
            pack(name,2)
    else:
        train(sys.argv[1],int(sys.argv[2]))
