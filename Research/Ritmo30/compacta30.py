"""Destilación de las cuatro redes en una red de 16 canales. Brazo exploratorio."""
import json
from pathlib import Path
import sys
from functools import lru_cache

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
from datos30 import train_data,records
from red30 import KINDS,Layer,load,normalize,TIME


class Tiny(nn.Module):
    def __init__(self,n):
        super().__init__()
        self.model=nn.Sequential(nn.Conv1d(n,16,1),nn.BatchNorm1d(16),nn.SiLU(),
                                 *[Layer(16,d) for d in (1,2,4,8)],nn.BatchNorm1d(16),nn.SiLU())
        self.time=nn.Conv1d(16,1,1)
        self.gate=nn.Linear(48,1)

    def forward(self,x):
        z=self.model(x.transpose(1,2))
        clocks=self.time(z).squeeze(1)
        p=torch.cat([z[:,:,:7].mean(2),z[:,:,7:32].mean(2),z.mean(2)],1)
        return clocks,self.gate(p).flatten()


@torch.no_grad()
def teachers(b,x,device):
    probabilities=[]
    logits=[]
    for k in KINDS:
        # Cargar una copia privada para no cambiar el dispositivo de inferencia.
        import copy
        source,mu,std=load(b/(k+'.pt'))
        net=copy.deepcopy(source).to(device)
        rows=[]
        votes=[]
        for part in x.split(192):
            raw,g=net(normalize(part,mu,std).to(device))
            rows.append(raw.cpu()[:,:,0].softmax(1))
            votes.append(g.cpu())
        probabilities.append(torch.cat(rows))
        logits.append(torch.cat(votes))
    return torch.stack(probabilities).mean(0),torch.stack(logits).quantile(.25,dim=0)


def train(b):
    torch.manual_seed(30961)
    rng=np.random.default_rng(30961)
    device='mps' if torch.backends.mps.is_available() else 'cpu'
    data,y,_,_,_=train_data(b)
    x=torch.from_numpy(data)
    target=torch.tensor(y)
    teacher,logits=teachers(b,x,device)
    mu=x.mean((0,1))
    std=x.std((0,1)).clamp_min(.0015)
    x=normalize(x,mu,std)
    net=Tiny(x.shape[-1]).to(device)
    opt=torch.optim.AdamW(net.parameters(),lr=.004,weight_decay=.01)
    lr=torch.optim.lr_scheduler.CosineAnnealingLR(opt,32,eta_min=.00012)
    reference=.55*teacher+.45*torch.softmax(-.5*((TIME[None,:]-target[:,None])/.28)**2,1)
    votes=.6*torch.sigmoid(logits/2.)+.4*(target>0).float()
    for epoch in range(32):
        errors=[]
        for idx in np.array_split(rng.permutation(len(y)),56):
            v=x[idx]
            v=v*(1.+.035*torch.randn_like(v[:,:1]))+.008*torch.randn_like(v)
            a,g=(p.cpu() for p in net(v.to(device)))
            keep=target[idx]>0
            expected=a[keep].softmax(1)@TIME
            ce=F.cross_entropy(a[keep],reference[idx][keep])
            t=.50*target[idx][keep]+.50*(teacher[idx][keep]@TIME)
            loss=ce+F.smooth_l1_loss(expected,t,beta=.3)+F.binary_cross_entropy_with_logits(g/2.,votes[idx])
            opt.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(),2.)
            opt.step()
            errors.append(float(abs(expected.detach()-target[idx][keep]).mean()))
        lr.step()
        if epoch%5==0:
            print(epoch,round(float(np.mean(errors)),4),flush=True)
    net.eval().cpu()
    rows,c=records(b,'cal30')
    with torch.no_grad():
        _,g=net(normalize(torch.from_numpy(c),mu,std))
        cut=max(float(a) for r,a in zip(rows,g,strict=True) if r['control'])
    with (b/'compacta.pt').open('xb') as f:
        torch.save(dict(mu=mu,std=std,net=net.state_dict(),cut=cut),f)
    print('Compacta',sum(p.numel() for p in net.parameters()),cut,flush=True)


@lru_cache(maxsize=2)
def student(b):
    p=torch.load(b/'compacta.pt',map_location='cpu',weights_only=True)
    net=Tiny(len(p['mu']))
    net.load_state_dict(p['net'])
    return net.eval(),p['mu'],p['std'],p['cut']


@torch.inference_mode()
def infer(b,x):
    net,mu,std,cut=student(b)
    a,g=net(normalize(torch.from_numpy(x),mu,std))
    t=a.softmax(1)@TIME
    return [float(v) if q>cut else None for v,q in zip(t.tolist(),g.tolist(),strict=True)]


if __name__=='__main__':
    torch.set_num_threads(2)
    train(Path(sys.argv[1]))
