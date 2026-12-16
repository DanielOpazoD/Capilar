"""Entrenar los modelos sobre vistas de duración aleatoria, sin consultar los cortes de examen."""
import time
import numpy as np
import torch
from datos36 import ROOT,TRAIN
from red36 import Clock,SEEDS,loss


def prepare(device):
    # Guardar cuatro vistas por película. Estadísticos en alta precisión por bloque.
    parts=[]
    for bank in TRAIN:
        with np.load(ROOT/'alumnos'/(bank+'.npz')) as f:
            parts.append(tuple(f[k] for k in ['z','m','t','d']))
    z,m,t,d=[np.concatenate(v,axis=int(i<2)) for i,v in enumerate(zip(*parts))]
    del parts
    n=m.sum(dtype=float)
    sx=np.zeros(z.shape[-1]);ss=sx.copy()
    for j in range(0,len(t),128):
        a=z[:,j:j+128].astype('f')
        sx+=a.sum((0,1,2),dtype=float)
        ss+=(a*a).sum((0,1,2),dtype=float)
    mu=(sx/n).astype('f')
    sd=np.sqrt(np.maximum(.0025**2,ss/n-(sx/n)**2)).astype('f')
    for j in range(0,len(t),128):
        part=z[:,j:j+128].astype('f')
        z[:,j:j+128]=((part-mu)/sd).clip(-6,6)*m[:,j:j+128,:,None]
    print('formación',len(t),len(t)*4,z.shape,device,flush=True)
    return [torch.from_numpy(a).to(device) for a in (z,m,t,d)],torch.tensor(mu),torch.tensor(sd)


def train(batch,mu,sd,seed,device,epochs=21):
    path=ROOT/'pesos'/f'prefijo-{seed}.pt'
    if path.exists():
        return
    rng=np.random.default_rng(seed)
    torch.manual_seed(seed)
    z,m,t,d=batch
    model=Clock(len(mu)).to(device)
    opt=torch.optim.AdamW(model.parameters(),lr=.0034,weight_decay=.015)
    schedule=torch.optim.lr_scheduler.CosineAnnealingLR(opt,epochs,eta_min=.00014)
    print(seed,sum(p.numel() for p in model.parameters()),flush=True)
    start=time.monotonic()
    for e in range(epochs):
        order=rng.permutation(len(t))
        for i in range(0,len(t),160):
            j=order[i:i+160]
            ix=torch.as_tensor(np.tile(j,2),device=device)
            w=rng.integers(4,size=len(j))
            k=torch.as_tensor(np.r_[w,(w+rng.integers(1,4,size=len(j)))%4],device=device)
            a=z[k,ix].float()
            mask=m[k,ix]
            a=(a*(1.+.028*torch.randn_like(a[:,:1]))+.014*torch.randn_like(a))*mask[:,:,None]
            opt.zero_grad(set_to_none=True)
            v=loss(model(a,mask),mask,t[ix],d[ix],model.axis)
            v.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(),2.)
            opt.step()
        schedule.step()
        if e%5==0 or e==epochs-1:
            print(seed,e+1,round(float(v.detach()),4),round(time.monotonic()-start,2),flush=True)
    if not torch.isfinite(v).item():
        raise ValueError('Entrenamiento no finito')
    torch.save(dict(seed=seed,mu=mu,sd=sd,state=model.cpu().state_dict()),path.with_suffix('.part'))
    path.with_suffix('.part').replace(path)


if __name__=='__main__':
    torch.set_num_threads(3)
    dev='mps' if torch.backends.mps.is_available() else 'cpu'
    (ROOT/'pesos').mkdir(exist_ok=True)
    data=prepare(dev)
    for seed in SEEDS:
        train(*data,seed,dev)
