"""Afinar los dos lectores con y sin información del cuerpo del dedo."""
from pathlib import Path
import sys
import numpy as np
import torch
from torch.nn import functional as F
from red26 import TIMES,integrate,sample,load,predict
from entrenar26 import targets
from evaluar26 import read

SOURCES={'examen':2100,'interferencia':576,'umbral':432,'aprende':1800}
SEEDS=(2701,2702)
VIEWS=('plain','x')


def samples(h,z,view):
    x,t,s,g=[],[],[],[]
    for split,n in SOURCES.items():
        base=h if split=='aprende' else z
        bank=read(base/split/'truth.jsonl',n)
        with np.load(base/(split+'.npz')) as item:
            keys=item['keys']
            series=item[view]
            if len(set(keys))!=len(series) or not np.isfinite(series).all():
                raise ValueError('Muestras incorrectas')
            for k,y,v in zip(keys,item['hashes'],series,strict=True):
                row=bank[k]
                if row['hash']!=y:
                    raise ValueError('Registro de otra fuente')
                if not row['control']:
                    x.append(v)
                    t.append(row['cfg']['t90'])
                    s.append(row['cfg']['shape'])
                    g.append((split,row['group']))
    unique={}
    for i,k in enumerate(g):
        unique.setdefault(k,[]).append(i)
    return [torch.from_numpy(np.array(a,dtype='f')) for a in [x,t,s]],list(unique.values())


def fit(h,z,view,seed,epochs=22):
    torch.set_num_threads(2)
    torch.manual_seed(seed+101)
    rng=np.random.default_rng(seed+101)
    (x,t,s),groups=samples(h,z,view)
    net,rms=load(z/f'{view}-{seed}.pt')
    net.train()
    axis=torch.tensor(TIMES)
    opt=torch.optim.AdamW(net.parameters(),lr=.00072,weight_decay=.012)
    schedule=torch.optim.lr_scheduler.CosineAnnealingLR(opt,epochs,eta_min=.000055)
    print(view,seed,len(t),len(groups),flush=True)
    for epoch in range(epochs):
        losses=[]
        for ids in np.array_split(rng.permutation(len(groups)),24):
            rows=[groups[i] for i in ids]
            idx=torch.tensor(sum(rows,[]))
            sizes=[len(a) for a in rows]
            group=torch.repeat_interleave(torch.arange(len(ids)),torch.tensor(sizes))
            scale=torch.tensor(rng.uniform(.85,1.18,len(ids)),dtype=torch.float32)[group]
            v=(sample(x[idx],axis,scale)/rms).clamp(-5,5)
            v=v*(1+.035*torch.randn_like(v[:,:1]))+.009*torch.randn_like(v)
            target=t[idx]*scale
            logits=net(v)
            pred=integrate(logits,axis)
            curve=targets(axis,target,s[idx])
            # La misma escena conserva el reloj del relleno al variar el foco.
            mu=torch.zeros(len(ids)).index_add_(0,group,pred)/torch.tensor(sizes)
            loss=(F.smooth_l1_loss(pred,target,beta=.32)+2*F.binary_cross_entropy_with_logits(logits,curve)
                  +.22*F.smooth_l1_loss(pred,mu[group],beta=.32))
            opt.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(),2.)
            opt.step()
            losses.append(float((target-pred.detach()).abs().mean()))
        schedule.step()
        if epoch%5==0 or epoch==epochs-1:
            print(epoch+1,np.mean(losses),flush=True)
    with (h/f'{view}-{seed+100}.pt').open('xb') as f:
        torch.save(dict(net=net.state_dict(),rms=rms,view=view,seed=seed+100),f)


def bundle(h,view):
    return [load(h/f'{view}-{seed+100}.pt') for seed in SEEDS]


if __name__=='__main__':
    fit(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3],int(sys.argv[4]))
