"""Distribución temporal condicional a un cruce observado y evidencia separada de cruce."""
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import os,sys,time
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
from banco60 import ROOT,pool_init
from arbol60 import save,load,fold,evidence
from preparar60 import read

AXIS = np.linspace(-3.,3.,41,dtype='f')
class Events(nn.Module):
    def __init__(self,n,p):
        super().__init__()
        # Compartir la proyección en todos los instantes. Procesar la evolución
        # de cada canal y reunir el contexto de los otros relojes al final.
        self.point = nn.Sequential(nn.Linear(n,28),nn.SiLU(),nn.Linear(28,18),nn.SiLU())
        self.temporal = nn.Sequential(nn.Linear(46,14),nn.SiLU(),nn.Flatten(),
            nn.Linear(14*18,72),nn.SiLU(),nn.Dropout(.14))
        self.context = nn.Sequential(nn.Linear(p,72),nn.SiLU(),nn.Dropout(.18),nn.Linear(72,40),nn.SiLU())
        self.decision = nn.Sequential(nn.Linear(112,72),nn.SiLU(),nn.Dropout(.10),nn.Linear(72,len(AXIS)+1))

    def forward(self,x,b):
        y = self.temporal(self.point(x).transpose(1,2))
        return self.decision(torch.cat((y,self.context(b)),1))

def prepare(seq,c):
    t = seq[:,:,0]
    r = t-c[:,0,None]
    return np.concatenate([seq,np.stack([r,np.exp(-r*r),np.minimum(1.,np.abs(r))],2)],2).astype('f')

def scale(x):
    return x.mean(0),x.std(0).clip(.0001)

def tensor(x,m,s):
    return torch.from_numpy(((x-m)/s).clip(-5.,5.).astype('f'))

def target(y,c):
    d = (y[:,1]-c[:,0]).clip(AXIS[0],AXIS[-1])
    q = np.exp(-.5*((d[:,None]-AXIS)/.21)**2)
    return torch.tensor(np.c_[q/q.sum(1,keepdims=True),y[:,2],1.+.6*y[:,3]],dtype=torch.float32)

def train(job):
    j,start,epochs = job
    pool_init()
    torch.manual_seed(60660+j)
    h = read(start)
    y,c = h['y'],h['times']
    train = fold(y)!=j
    assert not set(y[train,0])&set(y[~train,0])
    xs = [prepare(h[k],c) for k in ('a','b')]
    ctx = evidence(c,h['f'])
    bm,bs = scale(ctx[train])
    xm,xsdev = scale(np.concatenate([a[train] for a in xs]).reshape(-1,xs[0].shape[2]))
    x = torch.stack([tensor(a,xm,xsdev) for a in xs])
    v = tensor(ctx,bm,bs)
    z = target(y,c)
    model = Events(x.shape[-1],v.shape[1])
    opt = torch.optim.AdamW(model.parameters(),lr=.003,weight_decay=.015)
    schedule = torch.optim.lr_scheduler.CosineAnnealingLR(opt,epochs,eta_min=.00035)
    ids = torch.from_numpy(np.where(train)[0])
    now = time.monotonic()
    for epoch in range(epochs):
        for batch in ids[torch.randperm(len(ids))].split(160):
            # Alternar intervenciones en el MISMO modelo para poder desactivar
            # el seguimiento sin cambiar el aprendizaje ni el resto de las variables.
            arm = (torch.rand(len(batch))<.36).long()
            pred = model(x[arm,batch],v[batch])
            q = z[batch]
            yes = q[:,-2]
            ce = -(F.log_softmax(pred[:,:-1],1)*q[:,:-2]).sum(1)
            valid = F.binary_cross_entropy_with_logits(pred[:,-1],yes)
            loss = (ce*yes*q[:,-1]).sum()/(yes.sum()+1.)+.48*valid
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(),2.)
            opt.step()
        schedule.step()
    parms = {k:v.detach().numpy() for k,v in model.state_dict().items()}
    parms.update(xm=xm,xs=xsdev,bm=bm,bs=bs)
    path = ROOT/f'pliegue-{start}-{j}.npz'
    np.savez(path,**parms)
    print(j,round(time.monotonic()-now,2),flush=True)

def read_net(p):
    net = Events(len(p['xm']),len(p['bm']))
    net.load_state_dict({k:torch.from_numpy(p[k]) for k in net.state_dict()})
    return net.eval(),p

@lru_cache(None)
def models():
    p = load('curva60')
    return [read_net({k[1:]:u for k,u in p.items() if k.startswith(str(j))}) for j in range(5)]

@torch.no_grad()
def distribution(seq,c,f,nets=None):
    a,b = prepare(seq,c),evidence(c,f)
    values = []
    for net,p in (models() if nets is None else nets):
        u = net(tensor(a,p['xm'],p['xs']),tensor(b,p['bm'],p['bs']))
        values.append(torch.cat((u[:,:-1].softmax(1),u[:,-1:].sigmoid()),1).numpy())
    return np.mean(values,0)

def summarize(c,dist):
    z = dist[:,:-1]
    beta = z.cumsum(1)
    def quantile(x):
        return np.minimum((beta<x).sum(1),len(AXIS)-1)
    idx = np.arange(len(z))
    j = quantile(.5)
    median = AXIS[j]+.15*((.5-beta[idx,j])/z[idx,j].clip(.00001)+.5)
    mean = z@AXIS
    # La probabilidad de quedar dentro del margen se integra alrededor de cada reloj.
    offsets = c-c[:,:1]
    band = (.62-abs(AXIS[None,None]-offsets[:,:,None]))/.24
    mass = np.sum(z[:,None,:]*band.clip(0.,1.),2)
    sd = np.sqrt(np.maximum(0.,z@(AXIS**2)-mean**2))
    votes = z@((.62-abs(AXIS[:,None]-AXIS[None,:]))/.24).clip(0.,1.)
    mode = (votes**6@AXIS)/(votes**6).sum(1).clip(.0001)
    stats = np.c_[median,mean,mode,sd,AXIS[quantile(.1)],AXIS[quantile(.9)],
          z[:,AXIS<-.49].sum(1),z[:,AXIS>.49].sum(1),mass,votes.max(1),dist[:,-1]]
    return np.c_[c,c[:,0]+median,c[:,0]+mode],stats

def combine(start):
    p = {}
    h = read(start)
    y,c = h['y'],h['times']
    out = {}
    for j in range(5):
        ix = fold(y)==j
        with np.load(ROOT/f'pliegue-{start}-{j}.npz') as z:
            net = read_net(dict(z))
            p.update({str(j)+k:z[k] for k in z.files})
        for code in ('a','b'):
            if code not in out:
                out[code] = np.zeros((len(c),len(AXIS)+1),'f')
            out[code][ix] = distribution(h[code][ix],c[ix],h['f'][ix],[net])
    np.savez(ROOT/f'fuera-{start}.npz',key=h['key'],**out)
    if start==0:
        save('curva60',p)
    ok = (y[:,2]>0)&(y[:,3]>0)
    for k in ('a','b'):
        sec,stats = summarize(c,out[k])
        for j in (0,-2,-1):
            e = abs(y[ok,1]-sec[ok,j])
            print(k,j,len(e),(e<.5).sum(),e.mean().round(4),flush=True)

if __name__=='__main__':
    pool_init()
    start = int(sys.argv[1]) if len(sys.argv)>1 else 0
    with ProcessPoolExecutor(int(os.getenv('NCPU','3')),initializer=pool_init) as pool:
        list(pool.map(train,[(j,start,18) for j in range(5)]))
    combine(start)
