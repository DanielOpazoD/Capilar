"""Aprendizaje de la trayectoria y de los contrastes dentro de cada escena."""
from pathlib import Path
import time
import sys
import numpy as np
import torch
from torch.nn import functional as F
from datos30 import train_data
from red30 import Model,TIME,normalize,outputs,KINDS


def centered_error(t,y,g):
    error=t-y
    means=torch.zeros(int(g.max())+1,dtype=t.dtype).index_add_(0,g,error)
    return error-(means/torch.bincount(g).clamp_min(1))[g]


def loss(output,y,d,groups,prefix,kind):
    raw,logits=output
    keep=y>0
    # Dar igual peso conjunto a señales y controles. El detector no ve el
    # T90 ni sabe si esta escena tiene un comienzo compartido en inferencia.
    det=F.softplus(torch.where(keep,-logits,logits))
    binary=.5*det[keep].mean()+.5*det[~keep].mean() if (~keep).any() else det.mean()
    if not keep.any():
        return binary,binary
    r=raw[keep]
    t=y[keep]
    pdf,mean,_,area=outputs(r)
    estimate=.65*mean+.35*area
    s=TIME[None,:]-t[:,None]
    target=torch.softmax(-.5*(s/.255)**2,1)
    density=F.cross_entropy(r[:,:,0],target,reduction='none')
    before=F.binary_cross_entropy_with_logits(r[:,:,1],torch.sigmoid(-s/.20),reduction='none').mean(1)
    error=F.smooth_l1_loss(estimate,t,reduction='none',beta=.32)
    # Supervisión independiente de la fracción que queda por recuperar.
    # La transformación logarítmica conserva resolución alrededor del 10 %.
    z=F.logsigmoid(r[:,:,2]).clamp_min(-5.)
    reference=d[keep].clamp_min(.0068).log()
    tail=F.smooth_l1_loss(z,reference,beta=.4,reduction='none').mean(1)
    weight=1.+prefix[keep]*float(kind!='directa')*1.6
    score=error+.26*density+1.9*before+.42*tail
    if kind!='directa':
        contrast=centered_error(estimate,t,groups[keep])
        score=score+.80*F.smooth_l1_loss(contrast,torch.zeros_like(t),beta=.40,reduction='none')
    if kind=='ritmo':
        # Penalizar confundir un control con una recuperación parecida.
        pos=logits[keep]
        neg=logits[~keep]
        if len(neg):
            binary=binary+F.softplus(1.+neg[:,None]-pos[None,:]).mean()
        binary=binary*2.5
    return (score*weight).sum()/weight.sum()+.48*binary,(estimate.detach()-t).abs().mean()


def train(b,kind,epochs=34):
    torch.set_num_threads(2)
    seed=KINDS[kind]
    torch.manual_seed(seed)
    rng=np.random.default_rng(seed)
    x,y,d,families,common=train_data(b)
    x,y,d,common=map(torch.from_numpy,(x,y,d,common))
    mu=x.mean((0,1))
    std=x.std((0,1)).clamp_min(.0015)
    device='mps' if torch.backends.mps.is_available() else 'cpu'
    net=Model(x.shape[2],kind).to(device)
    z=normalize(x,mu,std)
    del x
    optimizer=torch.optim.AdamW(net.parameters(),lr=.0031,weight_decay=.012)
    sched=torch.optim.lr_scheduler.CosineAnnealingLR(optimizer,epochs,eta_min=.00009)
    print(kind,device,z.shape,len(families),int((y>0).sum()),sum(p.numel() for p in net.parameters()),flush=True)
    start=time.perf_counter()
    for epoch in range(epochs):
        errors=[]
        net.train()
        for idx in np.array_split(rng.permutation(len(families)),64):
            rows=[families[j] for j in idx]
            ix=torch.tensor(sum(rows,[]))
            g=torch.repeat_interleave(torch.arange(len(rows)),torch.tensor(list(map(len,rows))))
            v=z[ix]
            target=y[ix]
            deficit=d[ix]
            if kind=='ritmo':
                # Aumento de datos sin cambiar etiquetas de presencia. Se
                # conserva el inicio y se modifica el tiempo restante en las
                # observaciones y etiquetas de desarrollo, jamás al inferir.
                knot=torch.empty(len(rows)).uniform_(.65,3.0)[g,None]
                factor=torch.empty(len(rows)).uniform_(.78,1.23)[g,None]
                target=target+(target-knot[:,0]).clamp_min(0.)*(factor[:,0]-1.)
                warped=TIME+(TIME-knot).clamp_min(0.)*(factor.reciprocal()-1.)
                index=((warped-TIME[0])/.125).clamp(0,len(TIME)-1.0001)
                j=index.long()
                f=index-j
                ix2=torch.arange(len(v))[:,None]
                v=torch.lerp(v[ix2,j],v[ix2,j+1],f[:,:,None])
                deficit=torch.lerp(deficit[ix2,j],deficit[ix2,j+1],f)
            v=v*(1+.045*torch.randn_like(v[:,:1]))+.012*torch.randn_like(v)
            if kind=='local':
                # Oclusiones aleatorias breves, también después del cruce.
                j=torch.rand(len(v),1)*12
                mask=((TIME-j).abs()<.22)&(torch.rand(len(v),1)<.32)
                v=v.masked_fill(mask[:,:,None],0.)
            # La convolución se ejecuta en Metal si está disponible. La
            # agrupación irregular y los contrastes se calculan en CPU.
            # Agrupar formas para no recompilar por cada longitud de lote.
            extra=(-len(v))%16 if device=='mps' else 0
            batch=torch.cat([v,v[:extra]]) if extra else v
            prediction=tuple(p[:len(v)].cpu() for p in net(batch.to(device)))
            objective,error=loss(prediction,target,deficit,g,common[ix],kind)
            optimizer.zero_grad(set_to_none=True)
            objective.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(),2.)
            optimizer.step()
            errors.append(float(error))
        sched.step()
        if epoch%4==0 or epoch+1==epochs:
            print(kind,epoch+1,round(float(np.mean(errors)),5),round(time.perf_counter()-start,1),flush=True)
    with (b/(kind+'.pt')).open('xb') as f:
        torch.save(dict(net=net.cpu().state_dict(),kind=kind,mu=mu,std=std,epochs=epochs),f)


if __name__=='__main__':
    train(Path(sys.argv[1]),sys.argv[2])
