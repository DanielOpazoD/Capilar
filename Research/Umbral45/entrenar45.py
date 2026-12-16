"""Aprendizaje supervisado en manos históricas. Las etiquetas no se suministran al lector."""
import argparse
import os
import time
import numpy as np
import torch
from torch.nn import functional as F
from fuentes45 import TRAIN
from red45 import SEEDS,ROOT,Sequence,Differential,path,digests
from banco45 import save


def dataset(names):
    data = []
    for name in names:
        source = ROOT/(name+'.npz')
        start = time.monotonic()
        while not source.is_file():
            if time.monotonic()-start>1800:
                raise TimeoutError(name)
            time.sleep(2)
        with np.load(source,allow_pickle=False) as f:
            data.append({k:f[k] for k in f.files})
    return {k:np.concatenate([v[k] for v in data]) for k in data[0]}


def robust(v,w):
    return 1.5*torch.log1p(.5*(v*(-w).exp()).square())+w


def weighted(v,m):
    return (v*m).sum()/m.sum().clamp_min(1.)


def sequence_loss(model,q):
    x,mask,d,drop,control = q
    b,n = mask.shape
    # Remuestrear el orden temporal sin exponer tiempo absoluto, duración ni etiquetas.
    # El contenido y la verdad local se deforman con exactamente los mismos índices.
    t = torch.arange(n,device=x.device,dtype=x.dtype)[None]
    speed = .8+.40*torch.rand((b,1),device=x.device)
    idx = (t*speed).round().long().clamp(max=n-1)
    m = mask.gather(1,idx)
    end = (13.+79.*torch.rand((b,1),device=x.device)).round()
    m = m*(t<end)*(t*speed<n-.5)*(torch.rand_like(m)>.018)
    v = x.gather(1,idx[:,:,None].expand(-1,-1,x.size(2)))
    r = d.gather(1,idx)
    change = drop.gather(1,idx)
    z = v+.020*torch.randn_like(v)
    level,s,p,a,bare,steady = model(z,m)
    tail = (m.sum(1,keepdim=True)-m.cumsum(1))<5.
    w = m*(1.+2.*tail)*(1.-control[:,None])
    w *= 1.+1.5*((r>.06)&(r<.16))
    logerr = level-(r+.015).log()
    passed = ((.10-r)/.005).sigmoid()
    # No aprender una etiqueta de detención antes de que cambie la señal.
    recent = ((change-.017)/.005).sigmoid()
    stalled = (change<.006)&(r>=.106)
    L = F.binary_cross_entropy_with_logits
    return (weighted(robust(logerr,s)+.60*abs(logerr)+.90*L(p,passed,reduction='none')+
              .32*L(a,recent,reduction='none')+.45*L(steady,stalled.float(),reduction='none'),w)
            +.30*weighted(L(bare,control[:,None].expand_as(m),reduction='none'),m))


def train(kind,data,seed,folder,steps,device):
    dest = path(kind,seed,folder)
    if dest.exists():
        return
    torch.manual_seed(seed)
    rng = np.random.default_rng([4501,seed])
    mask = data['m']
    values = data['x'][mask]
    mu = values.mean(0,dtype=float).astype('f')
    sd = values.std(0,dtype=float).clip(.001).astype('f')
    x = ((data['x']-mu)/sd).clip(-6.,6.)
    def make(v):
        return torch.as_tensor(v,dtype=torch.float32,device=device)
    if kind=='curva':
        net = Sequence(x.shape[2]).to(device)
        columns = tuple(map(make,(x,mask,data['d'],data['drop'],data['control'])))
        batch,epochs = 64,steps
    else:
        net = Differential(x.shape[2]).to(device)
        i = np.repeat(np.arange(len(x)),110)
        j = rng.integers(4,85,len(i))
        k = j+rng.integers(2,22,len(i))
        k = np.minimum(k,89)
        ok = mask[i,j]&mask[i,k]&(data['d'][i,j]<.45)
        i,j,k = i[ok],j[ok],k[ok]
        delta = 10.*(data['d'][i,j]-data['d'][i,k])
        columns = tuple(map(make,(x[i,j],x[i,k],delta)))
        batch,epochs = 3072,max(16,steps//2)
    opt = torch.optim.AdamW(net.parameters(),lr=.0028,weight_decay=.015)
    schedule = torch.optim.lr_scheduler.CosineAnnealingLR(opt,epochs,eta_min=.00012)
    start = time.monotonic()
    for ep in range(epochs):
        for idx in torch.as_tensor(rng.permutation(len(columns[0])),device=device).split(batch):
            tensors = tuple(v[idx] for v in columns)
            if kind=='curva':
                loss = sequence_loss(net,tensors)
            else:
                a,b,y = tensors
                p,s = net(a+.015*torch.randn_like(a),b+.015*torch.randn_like(b))
                loss = (robust(p-y,s)+.58*abs(p-y)).mean()
            opt.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(),3.)
            opt.step()
        schedule.step()
        if ep%16==0 or ep==epochs-1:
            print(kind,seed,ep+1,round(float(loss.detach()),3),round(time.monotonic()-start,1),flush=True)
    assert torch.isfinite(loss)
    torch.save(dict(model=net.cpu().state_dict(),mu=torch.tensor(mu),sd=torch.tensor(sd)),dest.with_suffix('.part'))
    dest.with_suffix('.part').replace(dest)


def run(folder,names,epochs):
    torch.set_num_threads(2)
    (ROOT/folder).mkdir(parents=True,exist_ok=True)
    data = dataset(names)
    n = len(data['x'])
    assert max(data['seed'])<1440000
    summary = dict(videos=n,hands=len(set(data['seed'])),samples=int(data['m'].sum()),banks=names,
                   groups=np.bincount(data['family']).tolist())
    print(summary,flush=True)
    device = os.getenv('DEVICE','mps' if torch.backends.mps.is_available() else 'cpu')
    for s in SEEDS:
        for k in ('curva','cambio'):
            train(k,data,s,folder,epochs,device)
    save(ROOT/folder/'entrenamiento.json',dict(summary,weights=digests(folder)))


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--piloto',action='store_true')
    args = parser.parse_args()
    if args.piloto:
        run('piloto',('curso',),44)
    else:
        run('modelos',TRAIN,60)
