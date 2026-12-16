"""Entrenamiento por familias con déficit conocido. Jamás importa una tabla de examen."""
from collections import defaultdict
import json
import sys
import time
import numpy as np
import torch
from torch.nn import functional as F
from campos35 import AXIS,TRAIN,ROOT,source
from simular33 import deficit
from formar33 import truth as prior
from red35 import Clock,BRANCHES,SEEDS,scale


def examples(bank,mode):
    if bank not in TRAIN:
        raise ValueError('Banco de formación no autorizado')
    with np.load(ROOT/'optica'/(bank+'-'+mode+'.npz')) as f:
        keys,hashes,x,m=(f[k] for k in ('keys','hashes','z','mask'))
    truth={r['key']:r for r in map(json.loads,(source(bank)/'truth.jsonl').read_text().splitlines())}
    rows=[truth[k] for k in keys]
    if not all(r.get('hash',r.get('sha256'))==h for r,h in zip(rows,hashes,strict=True)):
        raise ValueError('Hashes incompatibles')
    if bank in ('forma30','curso','aprende'):
        t,d=prior(bank,rows,np.broadcast_to(AXIS,(len(x),len(AXIS))))
    else:
        t=np.array([r['T'] or 0. for r in rows],'f')
        d=np.stack([deficit(AXIS,r) for r in rows]).astype('f')
    return x,m,t,d,rows


def collect(mode):
    data=[]
    indices={}
    slow=[]
    same=[]
    for bank in TRAIN:
        x,m,t,d,rows=examples(bank,mode)
        shift=sum(len(b[0]) for b in data)
        groups=defaultdict(dict)
        for i,r in enumerate(rows):
            j=i+shift
            if bank=='aula':
                indices[r['key']]=j
            if bank=='gemelos' and r['twin'] in indices:
                same.append((indices[r['twin']],j))
            if bank in ('forma','contraste'):
                groups[r['seed']][r['kind']]=j
        for g in groups.values():
            for a,b in [('a','b'),('b','c'),('a','c'),('base','tardia'),('a','ruido'),('ruido','c')]:
                if a in g and b in g:
                    slow.append((g[a],g[b]))
            for a,b in [('b','sinFoco'),('b','ruido'),('base','ruido')]:
                if a in g and b in g:
                    same.append((g[a],g[b]))
        data.append((x,m,t,d))
    x,m,t,d=map(np.concatenate,zip(*data,strict=True))
    assert all(t[a]==t[b] for a,b in same)
    assert all(t[a]<t[b] for a,b in slow)
    print(mode,len(t),len(slow),'contrastes',len(same),'réplicas',flush=True)
    return x,m,t,d,np.asarray(slow),np.asarray(same)


def augment(data):
    # Contraste adicional en tiempo físico. Cambiar la rapidez después del nudo
    # por interpolación lineal. Uso exclusivo en entrenamiento del tercer brazo.
    x,m,t,d,slow,same=data
    rng=np.random.default_rng(35101)
    last=np.max(AXIS*m,1)
    use=np.flatnonzero((t>4.5)&(t<12.)&(last>t+2.))
    k=rng.uniform(2.,4.,(len(use),1))
    rate=rng.uniform(.79,1.22,(len(use),1))
    a=AXIS+np.maximum(0.,AXIS-k)*(1./rate-1.)
    s=np.clip((a-.25)*5,0,len(AXIS)-1)
    j=s.astype(int).clip(0,len(AXIS)-2)
    w=(s-j).astype('f')
    def interp(z):
        if z.ndim==3:
            p=w[:,:,None]
        else:
            p=w
        return z[use[:,None],j]*(1.-p)+z[use[:,None],j+1]*p
    extra=(interp(m)>.60)&(a<=last[use,None])
    labels=(k[:,0]+(t[use]-k[:,0])*rate[:,0]).astype('f')
    pairs=np.column_stack([use,np.arange(len(use))+len(t)])
    print('Ritmos aumentados',len(pairs),flush=True)
    return (np.concatenate([x,interp(x)]),np.vstack([m,extra.astype('f')]),np.r_[t,labels],
            np.vstack([d,interp(d)]),np.vstack([slow,pairs]),same)


def pack(data,device):
    x,m,t,d,slow,same=data
    mask=torch.from_numpy(m)
    z=torch.from_numpy(x)
    sample=z[mask>0.]
    mu=sample.mean(0)
    sd=sample.std(0).clamp_min(.002)
    tensors=(scale(z,mu,sd,mask),mask,torch.from_numpy(t),torch.from_numpy(d))
    return tuple(a.to(device) for a in tensors),mu,sd,slow,same


def cost(out,axis,ref,curve,m):
    t,gate,w,sv,logd,peak,integ,cross=out
    true=ref>0
    dt=axis-ref[:,None]
    loc=(-.5*(dt/.245).square()).softmax(1)
    loss=-(loc*F.log_softmax(w,1)).sum(1)
    state=F.binary_cross_entropy_with_logits(sv,(-dt/.185).sigmoid(),reduction='none')
    state=(state*m).sum(1)/m.sum(1).clamp_min(1.)
    label=curve.clamp_min(.0025).log()
    near=torch.exp(-.5*((label+2.302585)/.58).square())
    err=F.smooth_l1_loss(logd,label,beta=.23,reduction='none')
    recover=(m*(.4+2.8*near)*err).sum(1)/m.sum(1).clamp_min(1.)
    hit=F.smooth_l1_loss(t,ref,beta=.30,reduction='none')
    delta=(logd[:,1:]-logd[:,:-1]).relu()
    mono=(delta*m[:,1:]*m[:,:-1]).mean(1)
    cls=F.binary_cross_entropy_with_logits(gate,true.float())
    per=hit+.19*loss+2.*state+.95*recover+.18*mono+.12*abs(cross-ref)
    total=(per*true).sum()/true.sum().clamp_min(1.)+.65*cls
    # Cada miembro se lee por separado. Ni el compañero ni la respuesta entran en la red.
    errors=(t-ref)
    drop=errors[-32:]-errors[-64:-32]
    return total+.62*F.smooth_l1_loss(drop,torch.zeros_like(drop),beta=.28)


def train(branch,seed,batch,device,ordinary,epochs=22):
    out=ROOT/'pesos'/f'{branch}-{seed}.pt'
    if out.exists():
        return
    (z,m,t,d),mu,sd,slow,same=batch
    rng=np.random.default_rng(seed)
    torch.manual_seed(seed)
    model=Clock(len(mu)).to(device)
    opt=torch.optim.AdamW(model.parameters(),lr=.0034,weight_decay=.015)
    schedule=torch.optim.lr_scheduler.CosineAnnealingLR(opt,epochs,eta_min=.00012)
    start=time.monotonic()
    print(branch,seed,sum(p.numel() for p in model.parameters()),device,flush=True)
    for epoch in range(epochs):
        order=rng.permutation(ordinary)
        for i in range(0,len(order),192):
            idx=order[i:i+128]
            if len(idx)<128:
                idx=np.r_[idx,order[:128-len(idx)]]
            p=slow[rng.integers(0,len(slow),16)]
            q=same[rng.integers(0,len(same),16)]
            ids=torch.as_tensor(np.r_[idx,p[:,0],q[:,0],p[:,1],q[:,1]],device=device)
            x=z[ids]
            a=x*(1+.033*torch.randn_like(x[:,:1]))+.018*torch.randn_like(x)
            opt.zero_grad(set_to_none=True)
            loss=cost(model(a,m[ids]),model.axis,t[ids],d[ids],m[ids])
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(),2.)
            opt.step()
        schedule.step()
        if epoch in (0,5,11,epochs-1):
            print(branch,seed,epoch+1,round(float(loss.detach()),4),round(time.monotonic()-start,2),flush=True)
    if not np.isfinite(float(loss.detach())):
        raise ValueError('Pérdida no finita')
    out.parent.mkdir(exist_ok=True)
    torch.save(dict(branch=branch,seed=seed,epochs=epochs,net=model.cpu().state_dict(),mean=mu,std=sd),
               out.with_suffix('.part'))
    out.with_suffix('.part').replace(out)


def run(branch):
    device='mps' if torch.backends.mps.is_available() else 'cpu'
    data=collect(BRANCHES[branch])
    ordinary=len(data[0])
    if branch=='ritmo':
        data=augment(data)
    batch=pack(data,device)
    del data
    for seed in SEEDS:
        train(branch,seed,batch,device,ordinary)


if __name__=='__main__':
    torch.set_num_threads(3)
    for name in sys.argv[1:] or BRANCHES:
        run(name)
        if torch.backends.mps.is_available():
            torch.mps.empty_cache()
