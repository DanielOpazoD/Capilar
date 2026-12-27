"""Aprender en 640 familias. La duración sorteada del prefijo no depende de la etiqueta."""
import os
import time
import numpy as np
import torch
from torch.nn import functional as F
from red44 import Clock,Rest,path,SEEDS,ROOT


def robust(r,l):
    return 1.5*torch.log1p(.5*(r*(-l).exp()).square())+l


def optimize(kind,z,seed,device):
    dest = path(kind,seed)
    if dest.is_file():
        return
    torch.manual_seed(seed)
    rng = np.random.default_rng([44,seed])
    veto = kind=='veto'
    x = z['v'] if veto else z['f']
    valid = x if veto else x[z['m']>.5]
    mu = valid.mean(0,dtype=float).astype('f')
    sd = valid.std(0,dtype=float).clip(.002).astype('f')
    def data(a):
        return torch.tensor(a,dtype=torch.float32,device=device)
    f = data(np.clip((x-mu)/sd,-6.,6.))
    if veto:
        net = Rest(f.shape[-1]).to(device)
        target = data(z['u'])
        epochs,batch = 44,3072
    else:
        net = Clock(f.shape[-1]).to(device)
        target,at,t,visible = [data(z[k]) for k in ('d','at','t','m')]
        group = torch.tensor(z['g'],device=device,dtype=torch.long)
        epochs,batch = 64,96
    opt = torch.optim.AdamW(net.parameters(),lr=.0025,weight_decay=.025)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(opt,epochs,eta_min=.00008)
    start = time.monotonic()
    for epoch in range(epochs):
        for j in torch.tensor(rng.permutation(len(x)),device=device).split(batch):
            y = target[j]
            if veto:
                d,s,p = net(f[j]+.025*torch.randn_like(f[j]))
                error = (y+.015).log()-d
                fail = ((y-.10)/.012).sigmoid()
                loss = (robust(error,s)+.55*abs(error)+
                        .85*F.binary_cross_entropy_with_logits(p,fail,reduction='none')).mean()
            else:
                cut = 3.2+4.7*torch.rand((len(j),1),device=device)
                m = visible[j]*(at[j]<=cut)
                # Simular pérdidas de seguimiento y ocultación inicial.
                m = m*(torch.rand_like(m)>.025)*(at[j]>.14+.32*torch.rand_like(cut))
                zt = f[j]+.025*torch.randn_like(f[j])
                r,scale,cls,passage,d,c = net(zt,m)
                is_normal = (group[j]==0)
                event = is_normal&(t[j]<(m*at[j]).amax(1)-.20)
                fast = is_normal&(t[j]<=5.)
                timing = t[j].clamp_max(6.)-r
                w = fast.float()+.25*(is_normal&~fast).float()
                reg = ((robust(timing,scale)+.55*abs(timing))*w).sum()/w.sum().clamp_min(1.)
                cls_loss = F.cross_entropy(cls,group[j])
                ready = F.binary_cross_entropy_with_logits(passage,event.float())
                w = (group[j]!=2)[:,None]*m
                a = F.smooth_l1_loss(d.contiguous(),(y+.015).log().contiguous(),reduction='none',beta=.35)
                b = F.binary_cross_entropy_with_logits(c,((.10-y)/.014).sigmoid(),reduction='none')
                loss = reg+.55*cls_loss+.4*ready+.5*((a+b)*w).sum()/w.sum().clamp_min(1.)
            opt.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(),3.)
            opt.step()
        scheduler.step()
        if epoch%16==0 or epoch==epochs-1:
            print(kind,seed,epoch+1,round(float(loss.detach()),3),round(time.monotonic()-start,1),flush=True)
    assert torch.isfinite(loss)
    torch.save(dict(state=net.cpu().state_dict(),avg=torch.tensor(mu),sd=torch.tensor(sd)),dest.with_suffix('.part'))
    dest.with_suffix('.part').replace(dest)


if __name__=='__main__':
    if (ROOT/'politica.json').exists():
        raise FileExistsError('La política ya está fijada')
    (ROOT/'pesos').mkdir(exist_ok=True,parents=True)
    torch.set_num_threads(2)
    device = os.getenv('DEVICE','mps' if torch.backends.mps.is_available() else 'cpu')
    with np.load(ROOT/'formacion.npz',allow_pickle=False) as f:
        rows = {k:f[k] for k in f.files}
    for s in SEEDS:
        for k in ('reloj','veto'):
            optimize(k,rows,s,device)
