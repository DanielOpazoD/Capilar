"""Modelos de huella. La zona inicial, la trayectoria local y la fracción pendiente se aprenden juntas."""
from functools import lru_cache
from hashlib import sha256
import sys,time
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
from banco59 import ROOT,HERE,pool_init
from campo58 import XY

FOLDS = ('55','56','57')
class PrintNet(nn.Module):
    def __init__(self,n,m):
        super().__init__()
        # Primer bloque idéntico en cada parche. La vecindad se agrega en la propia malla.
        self.local = nn.Sequential(nn.Linear(46*n,36),nn.SiLU(),nn.Linear(36,18),nn.SiLU())
        self.full = nn.Sequential(nn.Linear(46*m,104),nn.SiLU(),nn.Dropout(.12),nn.Linear(104,44),nn.SiLU())
        self.join = nn.Sequential(nn.Linear(18*2+44+3,48),nn.SiLU(),nn.Linear(48,22),nn.SiLU())
        self.origin = nn.Linear(22,1)
        self.dynamic = nn.Linear(22,46)
        self.head = nn.Sequential(nn.Linear(44+22*2,96),nn.SiLU(),nn.Dropout(.08),nn.Linear(96,46*3+4))
        gap = ((XY[:,None]-XY[None])**2).sum(2)
        v = ((gap>0.)&(gap<=.26)).astype('f')
        self.register_buffer('adj',torch.from_numpy(v/v.sum(1,keepdims=True)))
        self.register_buffer('xy',torch.from_numpy(np.c_[XY,(XY*XY).sum(1)].astype('f')))

    def forward(self,x,c):
        q = self.local(x.transpose(1,2).flatten(2))
        v = self.full(c.flatten(1))
        h = self.join(torch.cat([q,self.adj@q,v[:,None].expand(-1,25,-1),self.xy[None].expand(len(v),-1,-1)],2))
        code = self.head(torch.cat([v,h.mean(1),h.amax(1)],1))
        origin = self.origin(h).squeeze(2).sigmoid()
        deficit = (self.dynamic(h).transpose(1,2)+code[:,None,92:138].transpose(1,2)).sigmoid()
        return origin,deficit*origin[:,None],code[:,46:92].sigmoid(),code[:,:46],code[:,138:]

def stats(x,k):
    z = x.reshape(-1,x.shape[-1])
    return {k+'m':z.mean(0,dtype=float).astype('f'),k+'s':z.std(0,dtype=float).clip(.001).astype('f')}

def as_tensor(v,p,k):
    return torch.from_numpy(((v-p[k+'m'])/p[k+'s']).clip(-6.,6.).astype('f'))

def learn(hold):
    pool_init()
    st = time.monotonic()
    seed = 59900+int(hold)
    torch.manual_seed(seed)
    seen = set()
    groups = []
    for key in FOLDS:
        with np.load(ROOT/f'verdad-{key}.npz') as truth:
            hands = set(truth['g'][:,0])
            assert not hands&seen and max(hands)<1590001
            seen.update(hands)
            if key==hold:
                continue
            with np.load(ROOT/f'diseno-{key}.npz') as q:
                groups.append([q['x'],q['c'],truth['y'],truth['d'],truth['p'],truth['g']])
    x,c,y,d,p,g = map(np.concatenate,zip(*groups))
    norm = dict(**stats(x,'x'),**stats(c,'c'))
    x,a = as_tensor(x,norm,'x'),as_tensor(c,norm,'c')
    time_grid = torch.from_numpy(c[:,:,0])
    y,d,p,g = [torch.from_numpy(v.astype('f')) for v in (y,d,p,g)]
    visible = g[:,2]
    target = torch.softmax(-.5*((time_grid-g[:,1:2])/.27)**2,1)
    net = PrintNet(x.shape[-1],a.shape[-1])
    epochs = 28
    opt = torch.optim.AdamW(net.parameters(),lr=.003,weight_decay=.035)
    step = torch.optim.lr_scheduler.CosineAnnealingLR(opt,epochs)
    print(hold,len(x),len(set(g[:,0].tolist())),flush=True)
    for ep in range(epochs):
        net.train()
        for j in torch.randperm(len(x)).split(192):
            origin,curve,prog,z,kind = net(x[j],a[j])
            def robust(q,r):
                return F.smooth_l1_loss(q,r,beta=.075,reduction='none').flatten(1).mean(1)
            geo = robust(origin,y[j])
            loc = robust(curve,d[j])
            trend = robust(prog,p[j])
            slope = robust(torch.diff(prog,dim=1),torch.diff(p[j],dim=1))
            delta = robust(curve[:,:,1:]-curve[:,:,:-1],d[j,:,1:]-d[j,:,:-1])
            cat = F.binary_cross_entropy_with_logits(kind,g[j][:,[2,3,4,5]],reduction='none')
            time_loss = F.cross_entropy(z,target[j],reduction='none')
            distance = (z.softmax(1).cumsum(1)-target[j].cumsum(1)).square().sum(1)
            loss = 4.*geo+5.*loc+5.*trend+.8*delta+1.5*slope
            loss += 1.3*cat[:,0]+.50*cat[:,1]+.16*cat[:,2]+.55*cat[:,3]
            loss += visible[j]*(time_loss+.38*distance)*(1.+.40*g[j,5])
            opt.zero_grad(set_to_none=True)
            loss.mean().backward()
            nn.utils.clip_grad_norm_(net.parameters(),1.5)
            opt.step()
        step.step()
        if ep%5==0 or ep+1==epochs:
            print(ep,round(time.monotonic()-st,1),round(loss.mean().item(),4),flush=True)
    np.savez(ROOT/f'huella-{hold}.npz',**norm,**{k:v.numpy() for k,v in net.state_dict().items()})

def save_model(name,m):
    path = ROOT/(name+'.npz')
    np.savez_compressed(path,**m)
    (HERE/(name+'.sha256')).write_text(sha256(path.read_bytes()).hexdigest()+'  '+path.name+'\n')

def pack():
    dst = {}
    for hold in FOLDS:
        with np.load(ROOT/f'huella-{hold}.npz') as part:
            dst.update({hold+k:part[k] for k in part})
    save_model('huella59',dst)

@lru_cache(None)
def load(name):
    h,f = (HERE/(name+'.sha256')).read_text().split()
    if f!=name+'.npz' or sha256((ROOT/f).read_bytes()).hexdigest()!=h:
        raise ValueError('Pesos incompatibles')
    with np.load(ROOT/f,allow_pickle=False) as p:
        return dict(p)

@lru_cache(None)
def model(fold):
    p = {k[2:]:v for k,v in load('huella59').items() if k.startswith(fold)}
    net = PrintNet(len(p['xm']),len(p['cm']))
    net.load_state_dict({k:torch.from_numpy(p[k]) for k in net.state_dict()})
    return net.eval(),p

@torch.no_grad()
def predict(x,c,fold=None):
    out = []
    for key in (FOLDS if fold is None else [fold]):
        net,n = model(key)
        origin,curve,prog,z,q = net(as_tensor(x,n,'x'),as_tensor(c,n,'c'))
        out.append([origin,curve,prog,z.softmax(1),q.sigmoid()])
    return tuple(torch.stack(col).mean(0).numpy() for col in zip(*out))

if __name__=='__main__':
    if sys.argv[1]=='pack':
        pack()
    else:
        learn(sys.argv[1])
