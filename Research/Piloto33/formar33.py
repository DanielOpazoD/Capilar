"""Formación supervisada de E0 con familias disjuntas. Sin acceso al examen."""
from pathlib import Path
import json
import time
import sys
import os
import numpy as np
import torch

from red33 import ARMS,SEEDS,N,Timer,cost,prepare
from simular33 import deficit
from series33 import ROOT,source
from fisica import remaining
import banco30

TRAIN=('forma30','curso','aprende')


def truth(bank,rows,t):
    if bank not in TRAIN:
        raise ValueError('No se admite este banco en formación')
    times=[]
    targets=[]
    for r,axis in zip(rows,t,strict=True):
        if bank=='forma30':
            T=0. if r['control'] else r['cfg']['t90']
            y=[banco30.deficit(a,r) for a in axis] if T else np.zeros_like(axis)
        elif bank=='curso':
            T=r['T']
            y=remaining(axis,T,r['shape'])
        else:
            T=r['T'] or 0.
            y=deficit(axis,r)
        times.append(T)
        targets.append(y)
    return np.asarray(times,'f'),np.asarray(targets,'f')


def collect():
    xs=[];ys=[];curves=[]
    for bank in TRAIN:
        with np.load(ROOT/'series'/(bank+'.npz')) as data:
            ok=data['reasons']==''
            raw=data['raw']
            labels={r['key']:r for r in map(json.loads,(source(bank)/'truth.jsonl').read_text().splitlines())}
            rows=[labels[k] for k in data['keys'][ok]]
            assert all(r.get('hash',r.get('sha256'))==d for r,d in zip(rows,data['hashes'][ok],strict=True))
            t,y=truth(bank,rows,raw[:,0,:,-1])
            print(bank,len(t),sum(t>0),flush=True)
            xs.append(raw);ys.append(t);curves.append(y)
    return np.concatenate(xs),np.concatenate(ys),np.concatenate(curves)


def train(work,data,arm,seed,dev,epochs=20):
    dest=work/f'{arm}-{seed}.pt'
    if dest.exists():
        return
    raw,labels,curves=data
    torch.manual_seed(seed)
    rng=np.random.default_rng(seed)
    start=time.monotonic()
    x=torch.from_numpy(prepare(raw,arm))
    mu=x.mean((0,1))
    sd=x.std((0,1)).clamp_min(.0015)
    valid=x[:,:,-2].contiguous().to(dev)
    axis=x[:,:,-1].contiguous().to(dev)
    z=((x-mu)/sd).clamp(-6.,6.).to(dev)
    y=torch.from_numpy(labels).to(dev)
    target=torch.from_numpy(curves).to(dev)
    net=Timer(ARMS[arm][2]).to(dev)
    opt=torch.optim.AdamW(net.parameters(),lr=.0035,weight_decay=.017)
    scheduler=torch.optim.lr_scheduler.CosineAnnealingLR(opt,epochs,eta_min=.00012)
    print(arm,seed,dev,len(x),sum(p.numel() for p in net.parameters()),flush=True)
    for epoch in range(epochs):
        net.train()
        steps=rng.permutation(len(x))
        for j in range(0,len(x),192):
            ids=steps[j:j+192]
            if len(ids)<192:
                ids=np.r_[ids,steps[:192-len(ids)]]
            ix=torch.as_tensor(ids,device=dev)
            v=z[ix]
            v=v*(1+.025*torch.randn_like(v[:,:1]))+.01*torch.randn_like(v)
            opt.zero_grad(set_to_none=True)
            result,gate=net(v,valid[ix])
            loss=cost(result,gate,axis[ix],y[ix],target[ix])
            loss.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(),2.)
            opt.step()
        scheduler.step()
        if epoch in (0,4,9,19):
            print(arm,seed,epoch+1,round(float(loss.detach()),4),round(time.monotonic()-start,1),flush=True)
    if not np.isfinite(float(loss.detach())):
        raise ValueError('Pérdida no finita')
    temp=dest.with_suffix('.part')
    torch.save(dict(weights=net.cpu().state_dict(),mean=mu,std=sd,context=ARMS[arm][2],seed=seed,epochs=epochs),temp)
    temp.replace(dest)


if __name__=='__main__':
    torch.set_num_threads(3)
    device='mps' if torch.backends.mps.is_available() else 'cpu'
    data=collect()
    for seed in SEEDS:
        for arm in (sys.argv[1:] or ARMS):
            train(ROOT,data,arm,seed,device)
