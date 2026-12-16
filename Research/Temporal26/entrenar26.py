"""Entrenamiento por grupos enteros. La supervisión se une después de extraer el vídeo."""
from pathlib import Path
import sys
import time
import numpy as np
import torch
from torch.nn import functional as F
from red26 import Crossing,TIMES,sample,integrate


def examples(root,features=None):
    from integridad26 import verify
    from evaluar26 import read
    verify(root,'aprender')
    labels = read(root/'aprender/truth.jsonl',1440)
    with np.load((features or root)/'aprender.npz') as data:
        x = data['x']
        rows = [labels[k] for k in data['keys']]
        if (len(data['keys'])!=len(x) or len(data['hashes'])!=len(x) or len(set(data['keys']))!=len(x)
                or any(r['hash']!=h for r,h in zip(rows,data['hashes']))):
            raise ValueError('Entrenamiento incompleto')
    # No usar el tiempo observado de aparición del blanco para cambiar el reloj.
    duration = np.array([r['cfg']['t90'] if not r['control'] else 0 for r in rows],dtype='f')
    shape = np.array([r['cfg']['shape'] for r in rows],dtype='f')
    groups = np.array([r['group'] for r in rows])
    unique = np.unique(groups)
    members = [np.where(groups==i)[0] for i in unique]
    return x,duration,shape,members


def targets(t,duration,shape):
    u = t[None,:]/duration[:,None].clamp(min=.01)
    progress = torch.sigmoid((duration[:,None]-t[None,:])/(.08+.038*duration[:,None]))
    # La mezcla conserva exactamente un décimo del déficit cuando t = T90.
    slow = -np.log((.1-.65*np.exp(-5))/.35)
    mix = .65*torch.exp(-5*u)+.35*torch.exp(-slow*u)
    b = torch.where(shape[:,None]>0,10**(-u**shape[:,None]),mix)
    mask = (duration[:,None]>0).float()
    return torch.stack([progress*mask,b*mask],dim=-1)


def train(root,seed,epochs=58,paired=True,device='cpu',features=None):
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    x,y,shape,members = examples(root,features)
    print('Observaciones, grupos y nulos',x.shape,len(members),sum(y==0),flush=True)
    x,y,shape = [torch.as_tensor(a,device=device) for a in (x,y,shape)]
    rms = torch.sqrt(x.square().mean(dim=(0,1))+.000025)
    axis = torch.tensor(TIMES,device=device)
    model = Crossing(x.shape[2]).to(device)
    opt = torch.optim.AdamW(model.parameters(),lr=.0024,weight_decay=.007)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(opt,epochs,eta_min=.00013)
    begin = time.monotonic()
    for epoch in range(epochs):
        order = rng.permutation(len(members))
        logs = []
        for batch in np.array_split(order,12):
            groups = [members[i] for i in batch]
            names = torch.as_tensor(np.repeat(np.arange(len(batch)),[len(g) for g in groups]),device=device)
            indices = torch.as_tensor(np.concatenate(groups),device=device)
            scale = torch.as_tensor(rng.uniform(.84,1.19,len(batch)),device=device,dtype=torch.float32)[names]
            z = sample(x[indices],axis,scale)/rms
            z = (z.clamp(-5,5)*(1+.06*torch.randn_like(z[:,:1]))+.014*torch.randn_like(z))
            duration = y[indices]*scale
            gt = targets(axis,duration,shape[indices])
            result = model(z)
            pred = integrate(result,axis)
            err = pred-duration
            curveloss = F.binary_cross_entropy_with_logits(result,gt)
            cost = F.smooth_l1_loss(pred,duration,beta=.38)+2.*curveloss
            if paired:
                # Minimizar la dispersión del error firmado dentro de una escena.
                # Si cambia el T90 real, se exige el mismo cambio en la predicción.
                mask = (names[None,:]==names[:,None]) & (duration[:,None]>0) & (duration[None,:]>0)
                paircost = torch.sqrt((err[None,:]-err[:,None]).square()+.04)-.2
                # Normalización original de 26A, incluye la diagonal en el divisor.
                cost = cost+.65*(mask*paircost).sum()/mask.sum().clamp(min=1)
            opt.zero_grad(set_to_none=True)
            cost.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(),2.)
            opt.step()
            logs.append(err.detach().abs().mean())
        scheduler.step()
        if epoch in (0,4,14,29,epochs-1):
            print(epoch+1,round(float(torch.stack(logs).mean()),4),round(time.monotonic()-begin,1),flush=True)
    torch.save(dict(net=model.cpu().state_dict(),rms=rms.cpu(),seed=seed,paired=paired),
               (features or root)/f'red-{seed}{"-libre" if not paired else ""}.pt')


if __name__=='__main__':
    torch.set_num_threads(4)
    root = Path(sys.argv[1])
    train(root,int(sys.argv[2]),paired='--libre' not in sys.argv,
          features=root/'espectral' if '--espectral' in sys.argv else None)
