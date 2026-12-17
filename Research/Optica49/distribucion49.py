"""Distribución del instante de recuperación en intervalos de 0,25 s."""
import numpy as np
import torch
from torch import nn
from luz49 import transform

GRID = np.arange(.125,10.,.25,dtype='f')

class TimeNet(nn.Module):
    def __init__(self,n):
        super().__init__()
        self.layers = nn.Sequential(nn.Linear(n,80),nn.SiLU(),nn.Dropout(.16),
             nn.Linear(80,48),nn.SiLU(),nn.Dropout(.12),nn.Linear(48,len(GRID)))

    def forward(self,x):
        return self.layers(x)

def train(x,t):
    mu = x.mean(0)
    scale = x.std(0).clip(.001)
    a = transform(x,mu,scale)
    prob = torch.softmax(-.5*((torch.tensor(GRID)[None,:]-torch.tensor(t,dtype=torch.float32)[:,None])/.21)**2,1)
    params = dict(mu=mu,scale=scale)
    for k in range(4):
        torch.manual_seed(491500+k)
        model = TimeNet(a.shape[1])
        opt = torch.optim.AdamW(model.parameters(),lr=.003,weight_decay=.03)
        for epoch in range(38):
            if epoch==29:
                opt.param_groups[0]['lr'] *= .33
            for i in torch.randperm(len(a)).split(128):
                p = torch.log_softmax(model(a[i]),1)
                loss = -(prob[i]*p).sum(1).mean()
                crps = torch.square(torch.cumsum(prob[i]-p.exp(),1)).mean()
                opt.zero_grad(set_to_none=True)
                (loss+6.*crps).backward()
                opt.step()
        for name,value in model.state_dict().items():
            params[str(k)+name] = value.detach().numpy()
    return params

def nets(m):
    out = []
    for i in range(4):
        a = TimeNet(len(m['mu']))
        a.load_state_dict({k[1:]:torch.as_tensor(x) for k,x in m.items() if k.startswith(str(i))})
        out.append(a.eval())
    return out

@torch.no_grad()
def posterior(x,models,m):
    a = transform(x,m['mu'],m['scale'])
    p = torch.stack([torch.softmax(model(a),1) for model in models]).mean(0).numpy()
    cdf = np.cumsum(p,1)
    def quantile(q):
        j = (cdf<q).sum(1).clip(0,len(GRID)-1)
        rows = np.arange(len(cdf))
        return GRID[j]+.125-.25*np.clip((cdf[rows,j]-q)/np.maximum(1.e-6,p[rows,j]),0.,1.)
    return quantile(.5),quantile(.1),quantile(.9)
