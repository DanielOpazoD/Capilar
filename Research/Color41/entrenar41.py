"""Ajuste multitarea por prefijos. No requiere las reservas de calibración ni de examen."""
from pathlib import Path
import os
import sys
import time
import numpy as np
import torch
from torch.nn import functional as F
from red41 import ROOT,Endpoint,SEEDS,resample


def load(path,device):
    with np.load(path,allow_pickle=False) as rows:
        keys = ('z','mask','d','offset','gap','t','paired','empty')
        z,m,*y = [rows[k] for k in keys]
    mu = z[m>.5].mean(0,dtype=float).astype('f')
    sd = z[m>.5].std(0,dtype=float).astype('f').clip(.002)
    z = ((z-mu)/sd).clip(-6.,6.)*m[:,:,None]
    return [torch.as_tensor(a,device=device) for a in (z,m,*y)],torch.tensor(mu),torch.tensor(sd)


def loss(net,x,m,end,d,offset,change,t,both,empty):
    blind,gap,sig,ld,passed,loc,ratio,ls,stage,aux = net(x,m)
    at = net.at[None]*end[:,None]
    def avg(a,w):
        return (a*w).sum()/w.sum().clamp_min(1.)
    def robust(delta,s):
        # Penalización de tipo Student con escala aprendida y suelo de ruido.
        return 1.5*torch.log1p(.5*(delta*s.neg().exp()).square())+s
    color = (at>=.65)*m*both[:,None]
    late = (at>=end[:,None]-.8)*m
    ok = (1.-empty[:,None])*m
    event = (t>0.)&(d[:,-1]<=.10)
    states = torch.where(empty>.5,2,event.long())
    classification = F.cross_entropy(stage,states)
    reference = avg(robust(blind[:,:,0]-offset,blind[:,:,1].clamp(-4.,1.)),color)
    color_loss = avg(robust(gap-change,sig.clamp(-4.5,1.)),color*(1.+late))
    tail = (change*late).sum(1)/late.sum(1).clamp_min(1.)
    color_loss += .18*avg(robust(aux[:,0]-tail,aux[:,1].clamp(-4.5,1.)),both)
    # Supervisar el déficit en vez de igualar el T90 a un corte del RGB de la cámara.
    kinetic = F.smooth_l1_loss(ld,d.clamp_min(.002).log(),reduction='none',beta=.28)
    passage = F.binary_cross_entropy_with_logits(passed,((.1-d)/.006).sigmoid(),reduction='none')
    shape = avg(.6*kinetic+passage,ok*(.5+torch.exp(-.5*((d-.10)/.065).square())))
    target = (-.5*((at-t[:,None])/.25).square()).masked_fill(m<.5,-1.e5).softmax(1)
    position = avg(-(target*loc.log_softmax(1)).sum(1),event)
    # Supervisar también el tiempo cuando el final aún no se ha visto.
    relative = t/end.clamp_min(1.)
    near = (t>0.)&(relative<1.55)
    duration = avg(robust(ratio-relative,ls),near)
    center = (loc.softmax(1)*at).sum(1)
    predicted = .5*(center+ratio*end)
    seconds = avg(F.smooth_l1_loss(predicted,t,reduction='none',beta=.4),event)
    a,b = predicted.chunk(2)
    consistent = avg(F.smooth_l1_loss(a,b,reduction='none',beta=.5),event.reshape(2,-1).all(0))
    return (classification+.45*reference+.55*color_loss+.75*shape+.55*position
            +.65*duration+.28*seconds+.12*consistent)


def train(arrays,mu,sd,device,seed,epochs,trial=False):
    dest = ROOT/('piloto' if trial else 'pesos')/f'color-{seed}.pt'
    dest.parent.mkdir(exist_ok=True,parents=True)
    if dest.exists() and not trial:
        return
    rng = np.random.default_rng(seed)
    torch.manual_seed(seed)
    z,m,d,offset,gap,t,paired,empty = arrays
    net = Endpoint().to(device)
    opt = torch.optim.AdamW(net.parameters(),lr=.0028,weight_decay=.02)
    schedule = torch.optim.lr_scheduler.CosineAnnealingLR(opt,epochs,eta_min=.00009)
    last = (net.axis*m).amax(1)
    start = time.monotonic()
    series = torch.cat((z,d[:,:,None],offset[:,:,None],gap[:,:,None]),2)
    for epoch in range(epochs):
        ids = rng.permutation(len(t))
        for i in range(0,len(t),128):
            batch = ids[i:i+128]
            idx = torch.as_tensor(np.tile(batch,2),device=device)
            n = len(batch)
            # Un prefijo aleatorio y otro de duración relativa variable. La red
            # ignora el T90 real, y el tiempo restante no es una característica.
            frac = np.r_[rng.uniform(.2,1.04,n),rng.uniform(.45,1.04,n)]
            chosen = rng.random(2*n)<.53
            target = rng.uniform(.68,2.15,2*n)
            bound = t[idx]*torch.as_tensor(target,dtype=torch.float32,device=device)
            limit = last[idx]*torch.as_tensor(frac,dtype=torch.float32,device=device)
            early = torch.as_tensor(chosen,device=device)&(bound<last[idx])&(t[idx]>.0)
            limit = torch.where(early,bound,limit).clamp_min(3.)
            data,mask,end = resample(series[idx],m[idx],limit,net.axis,net.at)
            x = data[:,:,:-3]
            x = (x*(1.+.022*torch.randn_like(x[:,:1]))+.012*torch.randn_like(x))*mask[:,:,None]
            opt.zero_grad(set_to_none=True)
            v = loss(net,x,mask,end,data[:,:,-3],data[:,:,-2],data[:,:,-1],t[idx],paired[idx],empty[idx])
            v.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(),2.)
            opt.step()
        schedule.step()
        if epoch%8==0 or epoch+1==epochs:
            print(seed,epoch+1,round(float(v.detach()),4),round(time.monotonic()-start,1),flush=True)
    if not torch.isfinite(v).item():
        raise ValueError('Pérdida no finita')
    torch.save(dict(seed=seed,state=net.cpu().state_dict(),mu=mu,sd=sd),dest.with_suffix('.part'))
    dest.with_suffix('.part').replace(dest)


if __name__=='__main__':
    trial = '--piloto' in sys.argv
    if (ROOT/'politica.json').exists():
        raise FileExistsError('Modelo ya fijado')
    torch.set_num_threads(2)
    device = os.getenv('DEVICE','mps' if torch.backends.mps.is_available() else 'cpu')
    arrays,mu,sd = load(ROOT/('piloto.npz' if trial else 'datos.npz'),device)
    for seed in (SEEDS[:1] if trial else SEEDS):
        train(arrays,mu,sd,device,seed,5 if trial else 44,trial)
