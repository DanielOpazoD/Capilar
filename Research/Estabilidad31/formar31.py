"""Experimento con y sin penalización de inestabilidad en las mismas observaciones."""
from pathlib import Path
import sys
import time
import numpy as np
import torch
from torch.nn import functional as F
from datos31 import training
from reloj31 import KINDS,TIME,Clock,normalize,distribution,encoded


def loss(raw,y,d,group,shared,pair,kind):
    mass,mean,surv,area=distribution(raw)
    estimate=.70*mean+.30*area
    dt=TIME-y[:,None]
    logmass=F.cross_entropy(raw[:,:,0],torch.softmax(-.5*(dt/.23)**2,1),reduction='none')
    timing=F.smooth_l1_loss(estimate,y,beta=.36,reduction='none')
    remaining=F.binary_cross_entropy_with_logits(raw[:,:,1],torch.sigmoid(-dt/.20),reduction='none').mean(1)
    predicted=F.logsigmoid(raw[:,:,2]).clamp_min(-5.)
    observed=torch.log(d.clamp_min(.0068))
    influence=.45+2.*torch.exp(-.5*((observed+2.302585)/.60)**2)
    trajectory=(F.smooth_l1_loss(predicted,observed,beta=.36,reduction='none')*influence).mean(1)
    residual=estimate-y
    average=torch.zeros(int(group.max())+1).index_add_(0,group,residual)/torch.bincount(group).clamp_min(1)
    relative=F.smooth_l1_loss(residual,average[group],beta=.36,reduction='none')
    # La misma escena con otro T90 debe seguir separándose. Se incluye el
    # contraste de duración en ambos brazos, también en el de referencia.
    task=timing+.30*logmass+1.8*remaining+.50*trajectory+.65*relative
    weights=1.+.75*shared.float()
    cost=(weights*task).sum()/weights.sum()
    if len(pair) and kind!='testigo':
        a,c=pair.T
        diff=F.smooth_l1_loss(estimate[a],estimate[c],beta=.22)
        cdf=torch.cumsum(mass[a]-mass[c],dim=1)
        cost=cost+.58*diff+.22*(cdf**2).sum(1).mean()*.125
    return cost,residual.detach().abs().mean()


def batches(groups,rng,lookup,n):
    for idx in np.array_split(rng.permutation(len(groups)),64):
        rows=[groups[i] for i in idx]
        orig=np.array(sum(rows,[]),dtype=int)
        who=np.repeat(np.arange(len(rows)),list(map(len,rows)))
        use=np.flatnonzero(lookup[orig]>=0)
        pairs=np.column_stack([use,len(orig)+np.arange(len(use))])
        yield (np.r_[orig,n+lookup[orig[use]]],np.r_[orig,orig[use]],
               torch.from_numpy(np.r_[who,who[use]]),torch.from_numpy(pairs))


def fit(b,d,kind,epochs=32):
    if kind not in KINDS:
        raise ValueError('Reloj desconocido')
    torch.set_num_threads(2)
    seed=31201 if kind!='escala' else 31202
    rng=np.random.default_rng(seed)
    torch.manual_seed(seed)
    start=time.perf_counter()
    x,y,target,groups,shared,ix,rep=training(b,d)
    n=len(y)
    lookup=np.full(n,-1)
    lookup[ix]=np.arange(len(ix))
    z=torch.from_numpy(encoded(np.concatenate([x,rep])))
    del x,rep
    y,target,shared=map(torch.from_numpy,(y,target,shared))
    mu=z[:n].mean((0,1))
    sd=z[:n].std((0,1)).clamp_min(.0015)
    z=normalize(z,mu,sd)
    device='mps' if torch.backends.mps.is_available() else 'cpu'
    net=Clock(z.shape[-1],kind).to(device)
    opt=torch.optim.AdamW(net.parameters(),lr=.0027,weight_decay=.018)
    sched=torch.optim.lr_scheduler.CosineAnnealingLR(opt,epochs,eta_min=.00009)
    print(kind,device,n,len(ix),len(groups),sum(p.numel() for p in net.parameters()),flush=True)
    for epoch in range(epochs):
        net.train()
        metric=[]
        for source,truth,g,pairs in batches(groups,rng,lookup,n):
            v=z[source]
            times=y[truth]
            signal=target[truth]
            # Tiempo aleatorio común a la familia, incluyendo su repetición.
            if kind=='escala':
                knot=torch.empty(int(g.max())+1,1).uniform_(.9,3.4)[g]
                factor=torch.empty(int(g.max())+1,1).uniform_(.80,1.22)[g]
                times=times+(times-knot[:,0]).clamp_min(0.)*(factor[:,0]-1.)
                t=TIME+(TIME-knot).clamp_min(0.)*(factor.reciprocal()-1.)
                pos=((t-TIME[0])/.125).clamp(0,len(TIME)-1.001)
                j=pos.long()
                blend=pos-j
                a=torch.arange(len(v))[:,None]
                clock=v[:,:,-1].clone()
                v=torch.lerp(v[a,j],v[a,j+1],blend[:,:,None])
                v[:,:,-1]=clock
                signal=torch.lerp(signal[a,j],signal[a,j+1],blend)
            v=v*(1+.035*torch.randn_like(v[:,:1]))+.010*torch.randn_like(v)
            extra=(-len(v))%16 if device=='mps' else 0
            batch=torch.cat([v,v[:extra]]) if extra else v
            opt.zero_grad(set_to_none=True)
            raw=net(batch.to(device))[:len(v)].cpu()
            value,mae=loss(raw,times,signal,g,shared[truth],pairs,kind)
            value.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(),2.)
            opt.step()
            metric.append(float(mae))
        sched.step()
        if (epoch+1)%4==0 or epoch==0:
            print(kind,epoch+1,round(float(np.mean(metric)),4),round(time.perf_counter()-start,1),flush=True)
    with (d/(kind+'.pt')).open('xb') as f:
        torch.save(dict(kind=kind,mu=mu,sd=sd,epochs=epochs,state=net.cpu().state_dict()),f)


if __name__=='__main__':
    for kind in sys.argv[3:]:
        fit(Path(sys.argv[1]),Path(sys.argv[2]),kind)
