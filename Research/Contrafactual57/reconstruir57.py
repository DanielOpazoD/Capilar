"""Descomposición contrafactual de las trayectorias cromáticas en 25 parches."""
from functools import lru_cache
from hashlib import sha256
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
from banco57 import ROOT,HERE
from espectro57 import design,centered
from luz49 import join

class Counterfactual(nn.Module):
    def __init__(self,n):
        super().__init__()
        self.start = nn.Linear(n,28)
        self.local = nn.ModuleList(nn.Sequential(nn.Linear(84,28),nn.SiLU(),nn.Dropout(.045),nn.Linear(28,28))
                                   for _ in range(4))
        self.shared = nn.Sequential(nn.Linear(28,5),nn.Flatten(),nn.Linear(230,48),nn.SiLU(),
                                    nn.Dropout(.09),nn.Linear(48,15))
        self.out = nn.Linear(28,14)
    def forward(self,x,z,c):
        h = self.start(x)
        for k,m in zip((1,2,4,8),self.local,strict=True):
            h = h+m(join(F.silu(h),k))
        a = self.shared(h)
        par = self.out(h)+a[:,None,:14]
        # Un término común, respuesta local del foco y residuo de cámara.
        change = (z*par[:,:,None,:12]).sum(3)+par[:,:,12:13]
        change = 4.*change*torch.sigmoid(a[:,None,14:15])
        clean = c-change
        ref = clean[:,-4:].sort(1).values[:,1:3].mean(1,keepdims=True)
        return clean-ref,a[:,14],par[:,:,13]

def pack(name,n):
    state = dict(count=n)
    for i in range(n):
        with np.load(ROOT/f'{name}-{i}.npz') as a:
            for k,v in a.items():
                if k in ('mu','sd') and name=='luz57':
                    assert i==0 or np.array_equal(state[k],v)
                    state[k] = v
                else:
                    state[str(i)+k] = v
    save(name,state)

def save(name,p):
    f = ROOT/(name+'.npz')
    np.savez_compressed(f,**p)
    (HERE/(name+'.sha256')).write_text(sha256(f.read_bytes()).hexdigest()+'  '+f.name+'\n')

@lru_cache(None)
def weights(name):
    h,file = (HERE/f'{name}.sha256').read_text().split()
    f = ROOT/file
    if file!=name+'.npz' or sha256(f.read_bytes()).hexdigest()!=h:
        raise ValueError('Firma incompatible en '+file)
    with np.load(f,allow_pickle=False) as z:
        return dict(z)

@lru_cache(None)
def models(name):
    p = weights(name)
    nets = []
    for i in range(int(p['count'].item())):
        if name=='luz57':
            model = Counterfactual(len(p['mu']))
        else:
            from tiempo57 import Timer
            model = Timer(len(p[str(i)+'mu']))
        model.load_state_dict({k:torch.tensor(p[str(i)+k]) for k in model.state_dict()})
        nets.append(model.eval())
    return p,nets

def tensor(x,p):
    return torch.from_numpy(np.ascontiguousarray(((x-p['mu'])/p['sd']).clip(-6.,6.),dtype='f'))

@torch.no_grad()
def reconstruct(a,b):
    obs,z,c,lo = design(a,b)
    p,nets = models('luz57')
    x = tensor(obs,p)
    predictions = [net(x,torch.from_numpy(z),torch.from_numpy(c)) for net in nets]
    clean,glare,latent = [torch.stack(v) for v in zip(*predictions)]
    return dict(raw=c,analytic=lo,clean=clean.mean(0).numpy(),sd=clean.std(0,unbiased=False).numpy(),
        glare=glare.sigmoid().mean(0).numpy(),energy=latent.sigmoid().mean(0).numpy(),red=z[:,:,:,2]*8.)

def standard(x):
    q = x.reshape(-1,x.shape[-1])
    return dict(mu=q.mean(0,dtype=float).astype('f'),sd=q.std(0,dtype=float).clip(.002).astype('f'))

def learn(index):
    import time
    from objetivos56 import SETS
    start = time.monotonic()
    torch.set_num_threads(1)
    torch.manual_seed(57076+index)
    arrays = []
    for k in SETS:
        with np.load(ROOT/f'optica-{k}.npz') as d:
            arrays.append(tuple(d[key] for key in ('x','local','c','y','glare','hand')))
    x,z,c,goal,light,hand = [np.concatenate(v) for v in zip(*arrays)]
    del arrays
    assert np.max(hand)<1560001
    print(len(x),len(set(hand)),len(set(hand[light==1])),int(light.sum()),flush=True)
    params = standard(x)
    x = tensor(x,params)
    z,c,y,b = [torch.from_numpy(u).float() for u in (z,c,goal,light)]
    power = ((c-y).abs().mean(2)/8.).clip(0.,1.)
    model = Counterfactual(x.shape[2])
    opt = torch.optim.AdamW(model.parameters(),lr=.0027,weight_decay=.045)
    epochs = (23,25)[index]
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt,epochs)
    for ep in range(epochs):
        for j in torch.randperm(len(x)).split(144):
            u,g,l = model(x[j],z[j],c[j])
            yj = y[j]
            patch = F.smooth_l1_loss(u,yj,beta=1.2)
            avg = F.smooth_l1_loss(u.mean(2),yj.mean(2),beta=.84)
            shape = F.smooth_l1_loss(u[:,3:]-u[:,:-3],yj[:,3:]-yj[:,:-3],beta=.77)
            loss = patch+(.67+.45*index)*avg+.27*shape+.6*F.binary_cross_entropy_with_logits(g,b[j])
            loss += .5*F.binary_cross_entropy_with_logits(l,power[j])
            opt.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(),2.)
            opt.step()
        sched.step()
        if ep%4==0 or ep+1==epochs:
            print(index,ep,float(loss.detach()),round(time.monotonic()-start,1),flush=True)
    params.update({k:v.detach().numpy() for k,v in model.state_dict().items()})
    np.savez(ROOT/f'luz57-{index}.npz',**params)

if __name__=='__main__':
    import sys
    if sys.argv[1]=='pack':
        pack('luz57',2)
    else:
        learn(int(sys.argv[1]))
