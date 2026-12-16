"""Aprender sobre cada instante de cada trayectoria de formación. Sin etiquetas en inferencia."""
import time
import sys
import numpy as np
import torch
from datos36 import TRAIN,examples
from causal36 import ROOT,features,History,SEEDS,loss,AXIS


def prepare():
    folder=ROOT/'historia'
    folder.mkdir(exist_ok=True)
    for b in TRAIN:
        dst=folder/(b+'.npz')
        if dst.exists():
            continue
        _,x,t,d=examples(b)
        z=np.concatenate([features(x[i:i+64]).astype('f2') for i in range(0,len(x),64)])
        with dst.with_suffix('.part').open('wb') as f:
            np.savez(f,z=z,m=x[:,:,-1],t=t,d=d)
        dst.with_suffix('.part').replace(dst)
        print(b,z.shape,flush=True)


def train(device):
    arrays=[]
    for bank in TRAIN:
        with np.load(ROOT/'historia'/(bank+'.npz')) as f:
            arrays.append([f[k] for k in ('z','m','t','d')])
    z,m,t,d=[np.concatenate(v).astype('f') for v in zip(*arrays)]
    del arrays
    visible=z[m>0]
    mu=visible.mean(0,dtype=float).astype('f')
    sd=visible.std(0,dtype=float).astype('f').clip(.002)
    del visible
    z-=mu
    z/=sd
    z*=m[:,:,None]
    z,m,t,d=(torch.from_numpy(x).to(device) for x in (z.clip(-6.,6.),m,t,d))
    axis=torch.tensor(AXIS,device=device)
    for seed in SEEDS:
        file=ROOT/'pesos'/f'historia-{seed}.pt'
        if file.exists():
            continue
        rng=np.random.default_rng(seed)
        torch.manual_seed(seed)
        net=History(len(mu)).to(device)
        opt=torch.optim.AdamW(net.parameters(),lr=.003,weight_decay=.012)
        schedule=torch.optim.lr_scheduler.CosineAnnealingLR(opt,24,eta_min=.0001)
        start=time.monotonic()
        print(seed,sum(p.numel() for p in net.parameters()),device,flush=True)
        for e in range(24):
            order=rng.permutation(len(t))
            for i in range(0,len(t),176):
                j=torch.as_tensor(order[i:i+176],device=device)
                a=z[j]
                aug=(a*(1.+.018*torch.randn_like(a[:,:1]))+.009*torch.randn_like(a))*m[j,:,None]
                opt.zero_grad(set_to_none=True)
                v=loss(net(aug),m[j],t[j],d[j],axis)
                v.backward()
                torch.nn.utils.clip_grad_norm_(net.parameters(),2.)
                opt.step()
            schedule.step()
            if e%6==0 or e==23:
                print(seed,e+1,round(float(v.detach()),4),round(time.monotonic()-start,2),flush=True)
        if not torch.isfinite(v).item():
            raise ValueError('Pérdida no finita')
        torch.save(dict(mu=torch.from_numpy(mu),sd=torch.from_numpy(sd),state=net.cpu().state_dict()),
                   file.with_suffix('.part'))
        file.with_suffix('.part').replace(file)


if __name__=='__main__':
    torch.set_num_threads(3)
    (ROOT/'pesos').mkdir(exist_ok=True)
    prepare()
    if '--solo-datos' not in sys.argv:
        train('mps' if torch.backends.mps.is_available() else 'cpu')
