"""Árbitro temporal. Compara el costo esperado de ubicar el cruce en cada reloj."""
from functools import lru_cache
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
from rasgos54 import N,BASE
from riesgo54 import load_weights

# Ventana en segundos respecto de la mezcla anterior. Incluye colas de ambos signos.
GRID = np.arange(-30,31,dtype='f')*.12

def matrices(d):
    x = d['image'][:,::2]
    t = .6+(d['span'][:,None]-.74)*np.linspace(0.,1.,46)
    mid = d['times'][:,BASE:BASE+1]
    rate = np.gradient(x,axis=1)
    near = t-mid
    a = np.concatenate([x,rate,t[:,:,None],near[:,:,None],np.tanh(near[:,:,None]*2.)],2)
    global_x = np.c_[d['x'][:,:48],d['times']-mid,d['span'],d['x'][:,48:52]]
    return {'shape':a.transpose(0,2,1).astype('f'),'context':global_x.astype('f'),
            'proposals':d['local'].astype('f')}

def standard(m,ii):
    p = {}
    for k,x in m.items():
        axis = {'shape':(0,2),'context':0,'proposals':(0,1)}[k]
        p[k+'M'] = x[ii].mean(axis=axis,keepdims=True)
        p[k+'S'] = x[ii].std(axis=axis,keepdims=True).clip(.002)
    return p

def inputs(m,p):
    return [torch.tensor(((x-p[k+'M'])/p[k+'S']).clip(-5.,5.)) for k,x in m.items()]

class Judge(nn.Module):
    def __init__(self):
        super().__init__()
        self.temporal = nn.Sequential(nn.Conv1d(17,20,3,padding=1),nn.BatchNorm1d(20),nn.SiLU(),
              nn.Conv1d(20,20,5,padding=2),nn.BatchNorm1d(20),nn.SiLU(),
              nn.Conv1d(20,12,5,dilation=2,padding=4),nn.BatchNorm1d(12),nn.SiLU(),nn.AvgPool1d(2),
              nn.Flatten(),nn.Dropout(.18),nn.Linear(276,48),nn.SiLU())
        self.shared = nn.Sequential(nn.Linear(64,40),nn.SiLU(),nn.Dropout(.16))
        self.gate = nn.Sequential(nn.Linear(88,64),nn.SiLU(),nn.Dropout(.12),nn.Linear(64,len(GRID)+2))
        self.candidate = nn.Sequential(nn.Linear(71,28),nn.SiLU(),nn.Dropout(.10))
        self.compare = nn.Sequential(nn.Linear(28+88,40),nn.SiLU(),nn.Linear(40,3))
    def forward(self,a,b,c):
        ctx = torch.cat([self.temporal(a),self.shared(b)],1)
        out = self.gate(ctx)
        pair = self.compare(torch.cat([self.candidate(c),ctx[:,None,:].expand(-1,N,-1)],2))
        return out[:,:-2],out[:,-2:],pair

def contrast(times,forecast):
    diff = times-times[:,BASE:]
    z = abs(GRID[None,None,:]-diff[:,:,None])
    loss = z.clip(0.,3.)+.48*np.clip((z-.34)/.32,0.,1.)
    risk = (loss*forecast[:,None,:]).sum(2)
    return risk[:,BASE:]-risk

def infer(m,idx,nets):
    x = [z[idx] for z in m]
    post,phase,v = [torch.stack(q).mean(0).numpy() for q in zip(*[(p.softmax(1),f.sigmoid(),t)
                  for p,f,t in [net(*x) for net in nets]])]
    e = .64*v[:,:,0]+.36*v[:,:,1]+.45*v[:,:,2]
    return dict(forecast=post,pause=phase[:,0],skill=phase[:,1],pair=e-e[:,BASE:])

@lru_cache(None)
def models():
    p = load_weights('red.sha256')
    nets = []
    for j in range(int(p['count'].item())):
        model = Judge()
        model.load_state_dict({k:torch.tensor(p[str(j)+k]) for k in model.state_dict()})
        nets.append(model.eval())
    return p,nets

@torch.no_grad()
def predict(d):
    params,nets = models()
    return infer(inputs(matrices(d),params),np.arange(len(d['span'])),nets)
