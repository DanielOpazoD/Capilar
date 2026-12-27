"""Control de dos frecuencias sobre tiempo físico, sin reescalar el entorno."""
from pathlib import Path
import sys
import numpy as np
import torch
from torch.nn import functional as F
from red26 import Crossing,integrate
from entrenar26 import targets
from aprender29 import samples,paired_error

# Las observaciones se remuestrean en 16 Hz hasta 12,5 s. Conservar toda
# la resolución inicial y promediar bloques de cuatro muestras en la cola.
AXIS=np.r_[np.arange(4,33)/16.,(np.arange(33,201,4)+1.5)/16.].astype('f')


def shrink(x):
    tail=x[:,33:201].reshape(len(x),42,4,x.shape[-1]).mean(2)
    return torch.cat([x[:,4:33],tail],dim=1)


def train(g,h):
    torch.set_num_threads(1)
    torch.manual_seed(29391)
    rng=np.random.default_rng(29391)
    x,y,s,members=samples(g,h,'x')
    x=shrink(x)
    axis=torch.tensor(AXIS)
    norm=torch.sqrt(x.square().mean((0,1))+.000016)
    z=(x/norm).clamp(-5.,5.)
    model=Crossing(x.shape[-1])
    opt=torch.optim.AdamW(model.parameters(),lr=.0028,weight_decay=.01)
    schedule=torch.optim.lr_scheduler.CosineAnnealingLR(opt,30,eta_min=.0001)
    print('Doble',x.shape,len(members),flush=True)
    for epoch in range(30):
        logs=[]
        for indices in np.array_split(rng.permutation(len(members)),40):
            groups=[members[j] for j in indices]
            count=torch.tensor(list(map(len,groups)))
            group=torch.repeat_interleave(torch.arange(len(groups)),count)
            ix=torch.tensor(sum(groups,[]))
            v=z[ix]
            v=v*(1.+.055*torch.randn_like(v[:,:1]))+.012*torch.randn_like(v)
            out=model(v)
            ref=targets(axis,y[ix],s[ix])
            estimate=integrate(out,axis)
            loss=(2.*F.binary_cross_entropy_with_logits(out,ref)
                  +F.smooth_l1_loss(estimate,y[ix],beta=.27)
                  +.46*paired_error(estimate,y[ix],group,count))
            opt.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(),2.)
            opt.step()
            logs.append(float((estimate.detach()-y[ix]).abs().mean()))
        schedule.step()
        if epoch%5==0 or epoch==29:
            print(epoch+1,round(float(np.mean(logs)),4),flush=True)
    with (g/'doble-x-29391.pt').open('xb') as f:
        torch.save(dict(net=model.state_dict(),rms=norm,kind='doble',view='x',seed=29391),f)


if __name__=='__main__':
    train(*map(Path,sys.argv[1:3]))
