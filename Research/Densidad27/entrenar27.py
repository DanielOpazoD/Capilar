"""Mismo calendario y etiquetas para tres representaciones. Sólo perfiles de entrenamiento."""
from pathlib import Path
import sys
import numpy as np
import torch
from torch.nn import functional as F
from evaluar26 import read
from red26 import Crossing,TIMES,sample,integrate,load,predict
from entrenar26 import targets

SEEDS=(2701,2702)
SOURCES={'aprender':1440,'luces':1600,'contraste':576,'estudio':1260}


def samples(root,prev,view):
    x,times,shape=[],[],[]
    for split,n in SOURCES.items():
        base=prev if split!='estudio' else root
        labels=read(base/split/'truth.jsonl',n)
        path=(base/(split+'.npz') if split!='estudio' else root/'rgb'/(split+'.npz')) if view=='prior' else root/(split+'.npz')
        with np.load(path) as data,np.load(root/(split+'.npz')) as ref:
            if not all(np.array_equal(data[k],ref[k]) for k in ('keys','hashes')):
                raise ValueError('Divergencia entre registros')
            series=data['plain' if view=='plain' else 'x']
            keys=data['keys']
            if len(set(keys))!=len(series) or not np.isfinite(series).all():
                raise ValueError('Entrada inválida')
            for i,(key,h) in enumerate(zip(keys,data['hashes'],strict=True)):
                row=labels[key]
                if row['hash']!=h:
                    raise ValueError('Huellas inconsistentes')
                if row['control']:
                    continue
                x.append(series[i])
                times.append(row['cfg']['t90'])
                shape.append(row['cfg']['shape'])
    return [torch.from_numpy(np.asarray(a,dtype='f')) for a in (x,times,shape)]


def train(root,prev,view,seed,epochs=60):
    torch.set_num_threads(3)
    torch.manual_seed(seed)
    rng=np.random.default_rng(seed)
    x,y,shape=samples(root,prev,view)
    print(view,seed,'observaciones',x.shape,flush=True)
    norm=torch.sqrt(x.square().mean(dim=(0,1))+.000016)
    axis=torch.tensor(TIMES)
    model=Crossing(x.shape[-1])
    opt=torch.optim.AdamW(model.parameters(),lr=.0028,weight_decay=.01)
    schedule=torch.optim.lr_scheduler.CosineAnnealingLR(opt,epochs,eta_min=.00014)
    for epoch in range(epochs):
        log=[]
        for ids in np.array_split(rng.permutation(len(x)),24):
            ix=torch.as_tensor(ids)
            scale=torch.as_tensor(rng.uniform(.84,1.20,len(ix)),dtype=torch.float32)
            z=(sample(x[ix],axis,scale)/norm).clamp(-5,5)
            z=z*(1+.060*torch.randn_like(z[:,:1]))+.014*torch.randn_like(z)
            duration=y[ix]*scale
            logits=model(z)
            pred=integrate(logits,axis)
            target=targets(axis,duration,shape[ix])
            loss=F.smooth_l1_loss(pred,duration,beta=.32)+2*F.binary_cross_entropy_with_logits(logits,target)
            opt.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(),2.)
            opt.step()
            log.append((pred-duration).detach().abs().mean())
        schedule.step()
        if epoch==0 or (epoch+1)%10==0:
            print(epoch+1,float(torch.stack(log).mean()),flush=True)
    torch.save(dict(net=model.state_dict(),rms=norm,seed=seed,view=view),root/f'{view}-{seed}.pt')


def models(root,view):
    return [load(root/f'{view}-{sd}.pt') for sd in SEEDS]


if __name__=='__main__':
    for seed in SEEDS:
        train(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3],seed)
