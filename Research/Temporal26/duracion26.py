"""Estimador de duración condicionado a que haya señal. Se calibra aparte del detector."""
import sys
from pathlib import Path
import numpy as np
import torch
from torch.nn import functional as F
from evaluar26 import read
from red26 import Crossing,TIMES,sample,integrate
from entrenar26 import targets


def examples(root):
    data,groups,times,shape = [],[],[],[]
    for split,n in [('aprender',1440),('luces',1600),('contraste',576)]:
        from integridad26 import verify
        verify(root,split)
        labels = read(root/split/'truth.jsonl',n)
        with np.load(root/(split+'.npz')) as part:
            x = part['x']
            if len(x)!=len(part['keys']) or len(x)!=len(part['hashes']):
                raise ValueError('Caché truncada')
            for i,(key,h) in enumerate(zip(part['keys'],part['hashes'])):
                r = labels[key]
                if r['hash']!=h:
                    raise ValueError('Huella distinta')
                if r['control']:
                    continue
                data.append(x[i])
                groups.append(r['cfg']['seed'])
                times.append(r['cfg']['t90'])
                shape.append(r['cfg']['shape'])
    idx = np.array(groups)
    groups = [np.where(idx==key)[0] for key in np.unique(idx)]
    return [torch.as_tensor(np.asarray(p,dtype='f')) for p in (data,times,shape)],groups


def interpolate(z,equal):
    # Sólo entre iluminaciones distintas de la misma escena y duración.
    k = torch.rand(equal.shape).masked_fill(~equal,-1.).argmax(dim=1)
    weights = torch.rand(len(k),1,1)*.45
    return torch.lerp(z,z[k],weights)


def train(root,seed,epochs=64,paired=True):
    torch.set_num_threads(4)
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    (x,y,shape),groups = examples(root)
    print('Curvas y escenas',x.shape,len(groups),flush=True)
    rms = torch.sqrt(x.square().mean(dim=(0,1))+.000025)
    clock = torch.tensor(TIMES)
    model = Crossing(x.shape[-1])
    opt = torch.optim.AdamW(model.parameters(),lr=.0025,weight_decay=.012)
    schedule = torch.optim.lr_scheduler.CosineAnnealingLR(opt,epochs,eta_min=.00012)
    for epoch in range(epochs):
        logs = []
        for batch in np.array_split(rng.permutation(len(groups)),20):
            selected = [groups[i] for i in batch]
            names = torch.as_tensor(np.repeat(np.arange(len(selected)),list(map(len,selected))))
            ix = torch.as_tensor(np.concatenate(selected))
            factor = torch.as_tensor(rng.uniform(.84,1.19,len(batch)),dtype=torch.float32)[names]
            duration = y[ix]*factor
            same = names[:,None]==names[None,:]
            equal = same & (duration[:,None]==duration[None,:])
            z = (sample(x[ix],clock,factor)/rms).clamp(-5,5)
            if epoch%3!=0:
                augmented = interpolate(z,equal)
                if paired:
                    z = augmented
            z = z*(1+.065*torch.randn_like(z[:,:1]))+.014*torch.randn_like(z)
            result = model(z)
            pred = integrate(result,clock)
            err = pred-duration
            curve = targets(clock,duration,shape[ix])
            loss = F.smooth_l1_loss(pred,duration,beta=.32)+2*F.binary_cross_entropy_with_logits(result,curve)
            dif = (err[:,None]-err[None,:]).square()
            paircost = torch.sqrt(dif+.0225)-.15
            weight = (.5*same+.9*equal).fill_diagonal_(0.)
            # Conservar la normalización histórica en la comparación congelada.
            if paired:
                loss = loss+(weight*paircost).sum()/same.sum().clamp_min(1)
            opt.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(),2.)
            opt.step()
            logs.append(err.detach().abs().mean())
        schedule.step()
        if (epoch+1)%8==0:
            print(epoch+1,float(torch.stack(logs).mean()),flush=True)
    path = root/('duracion' if paired else 'ablacion')
    path.mkdir(exist_ok=True)
    torch.save(dict(net=model.state_dict(),rms=rms,seed=seed),path/f'red-{seed}.pt')


if __name__=='__main__':
    train(Path(sys.argv[1]),int(sys.argv[2]),paired='--sin-pares' not in sys.argv)
