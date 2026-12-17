"""Reloj relativo independiente. Localiza el cruce sobre el eje del prefijo visible."""
from functools import lru_cache
from hashlib import sha256
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
from scipy.ndimage import gaussian_filter1d
from banco53 import ROOT,HERE

def features(b):
    src = b['dense'].astype('f')
    a = gaussian_filter1d(src,1.10,axis=1,mode='nearest')[:,::2]
    t = .60+(b['at']-b['onset']-.74)[:,None]*np.linspace(0.,1.,46)
    m = a[:,:,[0,1,2,3,7,8]]
    amp = np.maximum(1.4,np.mean(m[:,:3],1,keepdims=True))
    x = m/amp
    change = np.diff(x,axis=1,prepend=x[:,:1])
    red = a[:,:,4]
    slow = gaussian_filter1d(x,2.5,axis=1,mode='nearest')
    burn = np.maximum(0.,red-np.minimum.accumulate(red,axis=1))
    slope = np.gradient(slow,axis=1)
    aux = np.stack([t,np.broadcast_to(t[:,-1:],t.shape),burn,red,red/amp[:,:,0],np.gradient(red,axis=1),
          a[:,:,0]-a[:,:,1],a[:,:,2]-a[:,:,3],a[:,:,7]-a[:,:,8],a[:,:,0]-red],axis=2)
    u = np.concatenate([a,x,change,slope,aux],axis=2)
    return u.transpose(0,2,1).astype('f'),t.astype('f')

class Pulse(nn.Module):
    def __init__(self,n=44):
        super().__init__()
        self.start = nn.Conv1d(n,24,1)
        self.bridge = nn.ModuleList([nn.Sequential(nn.Conv1d(24,24,3,dilation=d,padding=d),
            nn.BatchNorm1d(24),nn.SiLU(),nn.Dropout1d(.07),nn.Conv1d(24,24,1)) for d in [1,2,4,8]])
        self.global_context = nn.Sequential(nn.Conv1d(24,8,1),nn.Flatten(),nn.Linear(8*46,80),
            nn.SiLU(),nn.Dropout(.12),nn.Linear(80,46+5))
        self.local = nn.Conv1d(24,3,1)

    def forward(self,x):
        h = self.start(x)
        for layer in self.bridge:
            h = F.silu(h+layer(h))
        y = self.global_context(h)
        p = self.local(h)
        return y[:,:46]+p[:,0],y[:,46:],p[:,1:]

def train():
    from datos52 import retrieve
    from entrenar52 import labels
    torch.set_num_threads(1)
    rows,b = retrieve('curso')
    source = {r['seed'] for r in rows}
    from observar53 import dataset
    for name in ('historia','piloto'):
        data,_ = dataset(name)
        assert not {r['seed'] for r in data}&source
    a,t = features(b)
    u = a.mean((0,2),keepdims=True)
    s = a.std((0,2),keepdims=True).clip(.0001)
    x = torch.tensor(((a-u)/s).clip(-6.,6.))
    mode,ok,T = labels(rows,b)
    y = torch.tensor(mode)
    goal = torch.tensor(T,dtype=torch.float32)
    time = torch.tensor(t)
    delay = torch.tensor(ok,dtype=torch.float32)
    marks = np.zeros_like(t)
    obs = [r for r in rows for _ in r['reader']['ix']]
    for j,r in enumerate(obs):
        now = t[j]+b['onset'][j]-r['start']
        if r['group']=='retoma':
            marks[j] = (now>=r['stop'])&(now<r['resume'])
        if r['group']=='parcial' and r.get('variant')!='activo' and not r.get('smooth'):
            marks[j] = now>r.get('stop',np.inf)
    phase = torch.stack([((time>=goal[:,None])&(goal[:,None]>0)).float(),torch.tensor(marks)],1)
    params = dict(u=u,s=s)
    for j,seed in enumerate([53153,53157,53161]):
        torch.manual_seed(seed)
        net = Pulse()
        dist = time-goal[:,None]
        target = (-.5*(dist/[.25,.32,.24][j])**2).softmax(1)
        optimum = torch.optim.AdamW(net.parameters(),lr=.0022,weight_decay=.028)
        epochs = 23
        sched = torch.optim.lr_scheduler.CosineAnnealingLR(optimum,epochs)
        for epoch in range(epochs):
            for ids in torch.randperm(len(t)).split(192):
                inp = x[ids]+torch.randn_like(x[ids])*.025
                q,state,v = net(inp)
                base = F.cross_entropy(q,target[ids],reduction='none')
                distance = (q.softmax(1).cumsum(1)-target[ids].cumsum(1)).abs().square().mean(1)
                weights = delay[ids]*(1.+[.35,1.2,.55][j]*(y[ids]==1))
                loss = ((base+18.*distance)*weights).sum()/weights.sum().clamp(min=1.)
                loss += 1.3*F.cross_entropy(state,y[ids])+1.25*F.binary_cross_entropy_with_logits(v,phase[ids])
                optimum.zero_grad()
                loss.backward()
                optimum.step()
            sched.step()
            if epoch%5==0:
                print(seed,epoch,flush=True)
        params.update({str(j)+k:v.numpy() for k,v in net.eval().state_dict().items()})
    path = ROOT/'fase.npz'
    np.savez_compressed(path,**params)
    (HERE/'red.sha256').write_text(sha256(path.read_bytes()).hexdigest()+'  '+path.name+'\n')

@lru_cache(None)
def load():
    h,k = (HERE/'red.sha256').read_text().split()
    path = ROOT/k
    if sha256(path.read_bytes()).hexdigest()!=h:
        raise ValueError('Revisar los pesos del reloj de fase')
    with np.load(path,allow_pickle=False) as a:
        p = dict(a)
    models = []
    for j in range(3):
        m = Pulse()
        m.load_state_dict({k:torch.tensor(p[str(j)+k]) for k in m.state_dict()})
        models.append(m.eval())
    return p,models

@torch.no_grad()
def infer(b):
    u,nets = load()
    src,t = features(b)
    x = torch.tensor(((src-u['u'])/u['s']).clip(-6.,6.))
    pred = [net(x) for net in nets]
    z,stage,part = [torch.stack([v[k].softmax(1) if k<2 else v[k].sigmoid() for v in pred]).mean(0).numpy() for k in range(3)]
    cdf = z.cumsum(1)
    i = np.arange(len(t))
    j = (cdf<.50).sum(1).clip(0,45)
    frac = ((cdf[i,j]-.50)/z[i,j].clip(.000001)).clip(0.,1.)
    step = t[:,1]-t[:,0]
    middle = t[i,j]+(.5-frac)*step
    width = ((cdf<.90).sum(1)-(cdf<.10).sum(1))*step
    top = t[i,z.argmax(1)]
    return np.c_[middle,width,top,stage,part[:,0,-1],part[:,1].max(1)]

def predict(b):
    return np.vstack([infer({k:x[i:i+128] for k,x in b.items()}) for i in range(0,len(b['at']),128)])

if __name__=='__main__':
    train()
