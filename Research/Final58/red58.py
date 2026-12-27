"""Dos redes por brazo. Fecha, evidencia de cruce, fase y evolución del déficit visible."""
from functools import lru_cache
from hashlib import sha256
import sys,time
import torch
from torch import nn
from torch.nn import functional as F
import numpy as np
from banco58 import ROOT,HERE,pool_init,old
from campo58 import SETS,MEAN
from luz49 import join
from reconstruir57 import tensor,standard

class Evolution(nn.Module):
    def __init__(self,n):
        super().__init__()
        self.start = nn.Linear(n,24)
        self.steps = nn.ModuleList(nn.Sequential(nn.Linear(72,28),nn.SiLU(),nn.Dropout(.06),
                                          nn.Linear(28,24)) for _ in range(4))
        self.state = nn.Linear(24,5)
        self.global_ = nn.Sequential(nn.Linear(24,7),nn.Flatten(),nn.Dropout(.08),
                nn.Linear(322,88),nn.SiLU(),nn.Dropout(.11),nn.Linear(88,50))
    def forward(self,x):
        a = self.start(x)
        for k,m in zip((1,2,4,8),self.steps,strict=True):
            a = F.silu(a+m(join(a,k)))
        u,v = self.global_(a),self.state(a)
        return u[:,:46]+v[:,:,0],u[:,46:],v[:,:,1:]

def masked(x,name):
    if name=='media58':
        x = x.clone()
        x[:,:,MEAN:] = 0.
    elif name!='campo58':
        raise ValueError(name)
    return x

def learn(name,i):
    t0 = time.monotonic()
    pool_init()
    torch.manual_seed(58039+i)
    rng = torch.Generator().manual_seed(58101+i)
    a,y,ref,seen = [],[],[],set()
    for k in SETS:
        a.append(np.load(ROOT/f'secuencia-{k}.npy'))
        with np.load(old.prior.ROOT/f'etiquetas-{k}.npz') as f:
            ids = set(f['hand'])
            assert not ids&seen and max(ids)<1560001
            seen.update(ids)
            y.append(f['y'])
            ref.append(f['signals'][:,:,0])
    y,ref = map(lambda q:torch.from_numpy(np.concatenate(q)),(y,ref))
    a = np.concatenate(a)
    # Frecuencia idéntica de los prefijos repetidos, pesos y semillas entre brazos.
    use = (y[:,6]>.51)|(torch.rand(len(y),generator=rng)<.55)
    a,y,ref = a[use.numpy()],y[use],ref[use]
    p = standard(a)
    x = masked(tensor(a,p),name)
    t = torch.from_numpy(a[:,:,0].copy())
    gap = t-y[:,:1]
    hit = y[:,1:2]
    cross = gap.mul(7.).sigmoid()*hit
    goal = (-.5*(gap/[.215,.30][i]).square()).softmax(1)
    label = y[:,[1,2,3,7]]
    print(name,i,len(y),len(seen),int(hit.sum()),flush=True)
    age = (gap/1.6).clip(-1.,1.)
    rate = torch.gradient(ref,dim=1)[0]/(t[:,1:2]-t[:,:1])
    net = Evolution(x.shape[2])
    count = [17,20][i]
    opt = torch.optim.AdamW(net.parameters(),lr=.0034,weight_decay=.043)
    step = torch.optim.lr_scheduler.CosineAnnealingLR(opt,count)
    for ep in range(count):
        for j in torch.randperm(len(y),generator=rng).split(232):
            logits,q,v = net(x[j])
            b = y[j]
            clf = F.binary_cross_entropy_with_logits(q,label[j],reduction='none')
            event = F.cross_entropy(logits,goal[j],reduction='none')
            dist = (logits.softmax(1).cumsum(1)-goal[j].cumsum(1)).square().sum(1)
            phase = F.binary_cross_entropy_with_logits(v[:,:,0],cross[j],reduction='none').mean(1)
            def huber(u,z):
                return F.smooth_l1_loss(u,z,beta=.08,reduction='none').mean(1)
            seconds = huber(v[:,:,1],age[j])
            debt = huber(v[:,:,2].sigmoid(),ref[j])
            flow = huber(v[:,:,3],rate[j].clip(-1.,.2))
            loss = b[:,1]*(event+.65*dist+1.5*seconds)*(1.+.78*b[:,2])
            loss += 1.20*phase+1.43*clf[:,0]+.50*clf[:,1]+.13*clf[:,2]+.60*clf[:,3]
            loss += b[:,4]*(3.7*debt+1.10*flow)
            w = b[:,6].sqrt()*(1.+.28*b[:,3])
            opt.zero_grad(set_to_none=True)
            (loss*w).mean().backward()
            nn.utils.clip_grad_norm_(net.parameters(),1.5)
            opt.step()
        step.step()
        if ep%4==0 or ep+1==count:
            print(name,i,ep,round(time.monotonic()-t0,1),flush=True)
    p.update({k:v.detach().numpy() for k,v in net.state_dict().items()})
    np.savez(ROOT/f'{name}-{i}.npz',**p)

def save_model(name,p):
    f = ROOT/(name+'.npz')
    np.savez_compressed(f,**p)
    (HERE/(name+'.sha256')).write_text(sha256(f.read_bytes()).hexdigest()+'  '+f.name+'\n')

def pack(name):
    q = {}
    for i in range(2):
        with np.load(ROOT/f'{name}-{i}.npz') as p:
            q.update({str(i)+k:v for k,v in p.items()})
    save_model(name,q)

@lru_cache(None)
def load(name):
    h,filename = (HERE/(name+'.sha256')).read_text().split()
    if filename!=name+'.npz' or h!=sha256((ROOT/filename).read_bytes()).hexdigest():
        raise ValueError('Se modificó el modelo '+name)
    with np.load(ROOT/filename,allow_pickle=False) as p:
        return dict(p)

@lru_cache(None)
def ensemble(name):
    q = load(name)
    nets = []
    for i in range(2):
        p = {k[1:]:v for k,v in q.items() if k.startswith(str(i))}
        net = Evolution(len(p['mu']))
        net.load_state_dict({k:torch.tensor(p[k]) for k in net.state_dict()})
        nets.append((net.eval(),p))
    return nets

@torch.no_grad()
def predict(a,name='campo58',curves=False):
    outs = []
    for net,p in ensemble(name):
        z,q,v = net(masked(tensor(a,p),name))
        outs.append((z.softmax(1),q.sigmoid(),v[:,:,0].sigmoid(),v[:,:,2].sigmoid(),v[:,:,3]))
    dist,context,phase,debt,rate = [torch.stack(x).numpy() for x in zip(*outs)]
    t = a[:,:,0]
    p = dist.mean(0)
    def quantile(v,k):
        return np.array([np.interp(k,z,x) for z,x in zip(v.cumsum(1)-.5*v,t)])
    center = quantile(p,.5)
    error = abs(t-center[:,None])
    mad = (error*p).sum(1)
    quality = (p*((.6-error)/.2).clip(0.,1.)).sum(1)
    summary = np.c_[center,context.mean(0),mad,quality,np.std([quantile(q,.5) for q in dist],0),
        quantile(p,.1),quantile(p,.9),phase.mean(0)[:,-3:].mean(1),debt.mean(0)[:,-3:].mean(1),
        rate.mean(0)[:,-4:].mean(1),debt.mean(0)[:,:3].mean(1)]
    keys = 'time visible resume glare null mad hit sd q10 q90 phase remaining rate initial'.split()
    entries = [dict(zip(keys,z.tolist(),strict=True)) for z in summary]
    if curves:
        for k,v in zip(('cross','debt','slope'),(phase,debt,rate)):
            for x,values in zip(entries,v.mean(0)):
                x[k] = values.tolist()
    return entries

if __name__=='__main__':
    if sys.argv[1]=='pack':
        for name in ('media58','campo58'):
            pack(name)
    else:
        learn(sys.argv[1],int(sys.argv[2]))
