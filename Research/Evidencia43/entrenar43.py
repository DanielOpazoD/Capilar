"""Entrenar nivel absoluto y diferencias entre dos muestras sin codificar cuál ocurre primero."""
import os
import time
import numpy as np
import torch
from torch.nn import functional as F
from banco43 import ROOT,records,save,AXIS
from red43 import SEEDS,features,Level,optics


def samples():
    with np.load(ROOT.parent/'r41/datos.npz',allow_pickle=False) as f:
        old = [f[k] for k in ('z','mask','d','empty','family')]
    extra = []
    for r in records('escuela'):
        with np.load(ROOT/'escuela'/'mallas'/(r['key']+'.npz'),allow_pickle=False) as f:
            extra.extend((x,d,r['seed']) for x,d in zip(f['x'],f['d'],strict=True))
    grids,d,hands = map(np.asarray,zip(*extra))
    add = [np.concatenate([optics(grids[i:i+64]) for i in range(0,len(grids),64)]),
           grids[:,:,-1],d,np.zeros(len(d)),hands]
    assert not set(hands)&set(old[-1])
    z,mask,d,empty,family = (np.concatenate((a,b)) for a,b in zip(old,add,strict=True))
    usable = (mask[:,2:8].sum(1)>=4)&(mask.sum(1)>=12)
    z,mask,d,empty,family = [v[usable] for v in (z,mask,d,empty,family)]
    info = dict(hands=len(set(family)),sequences=len(family),new=int(np.isin(family,hands).sum()),
                empty=int(empty.sum()),points=int(mask[:,8:].sum()))
    print(info,flush=True)
    save(ROOT/'formacion.json',info)
    return features(z,mask),mask.astype('f'),d.astype('f'),empty.astype('f')


def train(arrays,seed,device):
    path = ROOT/'pesos'/f'nivel-{seed}.pt'
    if path.exists():
        return
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    x,m,d,empty = arrays
    mu = x[m>.5].mean(0,dtype='d').astype('f')
    sd = x[m>.5].std(0,dtype='d').clip(.003).astype('f')
    norm = ((x-mu)/sd).clip(-6.,6.)
    net = Level().to(device)
    optimizer = torch.optim.AdamW(net.parameters(),lr=.003,weight_decay=.015)
    epochs = 42
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer,epochs,eta_min=.0001)
    start = time.monotonic()
    # Cada clip aporta el mismo número de pares. Los tiempos se sortean en ambos órdenes.
    pool = m.copy()
    pool[:,:2] = 0.
    pool *= (1.+1.75*(abs(d-.10)<.07))
    cdf = np.cumsum(pool,1,dtype='d')
    cdf /= cdf[:,-1:]
    for epoch in range(epochs):
        uniform = rng.random((len(x),32))
        draw = np.sum(uniform[:,:,None]>cdf[:,None],axis=2)
        ids = np.arange(len(x))[:,None]
        feats = torch.tensor(norm[ids,draw],device=device)
        target = torch.tensor(d[ids,draw],device=device)
        zero = torch.tensor(empty,device=device)
        order = rng.permutation(len(x))
        for i in range(0,len(order),192):
            j = torch.tensor(order[i:i+192],device=device)
            f,q = feats[j],target[j]
            f = f + torch.randn_like(f)*.018
            y,l,p,e = net(f)
            truth = (q+.015).log()
            delta = truth-y
            # Verosimilitud robusta y énfasis en cambios que podrían cruzar el 90 %.
            reg = (1.5*torch.log1p(.5*(delta*(-l).exp()).square())+l)
            cls = F.binary_cross_entropy_with_logits(p,((.10-q)/.012).sigmoid(),reduction='none')
            empty_loss = F.binary_cross_entropy_with_logits(e,zero[j,None].expand_as(e))
            w = (.35+.65*(1.-zero[j,None]))*(1.+.8*torch.exp(-((q-.10)/.06).square()))
            a,b = delta.chunk(2,1)
            pair = F.smooth_l1_loss(a.contiguous(),b.contiguous(),beta=.20)
            loss = ((reg+.72*cls)*w).mean()+.6*pair+.16*empty_loss
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(),2.)
            optimizer.step()
        scheduler.step()
        if epoch%10==0 or epoch+1==epochs:
            print(seed,epoch+1,float(loss.detach()),round(time.monotonic()-start,1),flush=True)
    assert torch.isfinite(loss)
    torch.save(dict(state=net.cpu().state_dict(),mu=torch.tensor(mu),sd=torch.tensor(sd)),
               path.with_suffix('.part'))
    path.with_suffix('.part').replace(path)


if __name__=='__main__':
    (ROOT/'pesos').mkdir(exist_ok=True)
    if (ROOT/'regla.json').is_file():
        raise FileExistsError('Regla ya fijada')
    torch.set_num_threads(2)
    a = samples()
    dev = os.getenv('DEVICE','mps' if torch.backends.mps.is_available() else 'cpu')
    for seed in SEEDS:
        train(a,seed,dev)
