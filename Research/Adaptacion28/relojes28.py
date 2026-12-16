"""Supervisión auxiliar de la luz de la yema y de la falange."""
from pathlib import Path
import sys
import numpy as np
import torch
from torch.nn import functional as F
from red26 import Crossing,TIMES,sample,integrate,load,predict
from entrenar26 import targets
from datos28 import TOTAL
from evaluar26 import read

SEEDS=(2817,2818)


def truth(r,j):
    tag=r['variant'][j]
    return r['light'+tag] if tag!='0' else 0.


def train(h,j,seed,epochs=34):
    torch.set_num_threads(2)
    torch.manual_seed(seed)
    rng=np.random.default_rng(seed)
    bank=read(h/'aprende'/'truth.jsonl',TOTAL['aprende'])
    with np.load(h/'aprende-par.npz') as f:
        rows=[bank[k] for k in f['keys']]
        if any(a!=r['hash'] for a,r in zip(f['hashes'],rows,strict=True)):
            raise ValueError('Relojes fuera de orden')
        x=torch.tensor(f['x'][:,j])
    y=torch.tensor([truth(r,j) for r in rows],dtype=torch.float32)
    shape=torch.tensor([r['lightShape'] for r in rows],dtype=torch.float32)
    rms=torch.sqrt(x.square().mean((0,1))+.000016)
    net=Crossing(x.shape[-1])
    opt=torch.optim.AdamW(net.parameters(),lr=.0027,weight_decay=.016)
    sched=torch.optim.lr_scheduler.CosineAnnealingLR(opt,epochs,eta_min=.00012)
    axis=torch.tensor(TIMES)
    print(j,seed,len(rows),flush=True)
    for epoch in range(epochs):
        loss_values=[]
        for batch in np.array_split(rng.permutation(len(y)),18):
            i=torch.tensor(batch)
            scale=torch.tensor(rng.uniform(.81,1.21,len(i)),dtype=torch.float32)
            obs=(sample(x[i],axis,scale)/rms).clamp(-5.,5.)
            obs=obs*(1.+.055*torch.randn_like(obs[:,:1]))+.01*torch.randn_like(obs)
            pred=net(obs)
            estimated=integrate(pred,axis)
            duration=y[i]*scale
            loss=F.smooth_l1_loss(estimated,duration,beta=.35)+2*F.binary_cross_entropy_with_logits(
                pred,targets(axis,duration,shape[i]))
            opt.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(),2.)
            opt.step()
            loss_values.append((estimated.detach()-duration).abs().mean().item())
        sched.step()
        if epoch%8==0 or epoch==epochs-1:
            print(epoch+1,float(np.mean(loss_values)),flush=True)
    with (h/f'luz-{j}-{seed}.pt').open('xb') as f:
        torch.save(dict(net=net.state_dict(),rms=rms,region=j,seed=seed),f)


def clocks(h,series):
    output=[]
    for j in [0,1]:
        nets=[load(h/f'luz-{j}-{seed}.pt') for seed in SEEDS]
        time,curve=predict(nets,series[:,j])
        output.extend([time.mean(0),time.std(0),curve[:,0,0]])
    return np.column_stack(output)


def attach(h,s,rows):
    with np.load(h/(s+'-par.npz')) as f:
        records=dict(zip(f['keys'],zip(f['hashes'],clocks(h,f['x']),strict=True),strict=True))
    for r in rows:
        if r['key'] in records:
            sha,p=records[r['key']]
            if sha!=r['hash']:
                raise ValueError('Reloj no correspondiente')
            r['light']=p
        elif 'clock' in r['p']:
            raise ValueError('Reloj ausente')


if __name__=='__main__':
    train(Path(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]))
