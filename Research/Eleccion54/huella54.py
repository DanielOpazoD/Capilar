"""Contraste espacial independiente con localización y supervisión de fracción pendiente."""
from functools import lru_cache
from hashlib import sha256
import numpy as np
import torch
from torch.nn import functional as F
from fase53 import Pulse
from banco54 import ROOT,HERE
from riesgo54 import load_weights

def traces(x):
    # Desplazamientos temporales de color y diferencias entre borde y centro.
    u = np.gradient(x[:,:,[2,4,5,6,8,11,12,13,18,19]],axis=1)
    return np.concatenate([x,u],axis=2).transpose(0,2,1).copy()

def fit():
    torch.set_num_threads(1)
    with np.load(ROOT/'campo-base.npz') as data:
        x = data['image']
        y,valid,seen,remaining = [torch.tensor(data[k],dtype=torch.float32) for k in ('y','ok','use','debt')]
        hands = data['ids']
    a = traces(x)
    t = torch.tensor(x[:,:,0])
    m,s = a.mean((0,2),keepdims=True),a.std((0,2),keepdims=True).clip(.001)
    z = torch.tensor(((a-m)/s).clip(-5.,5.))
    crossed = ((t-y[:,None])*7.).sigmoid()*valid[:,None]
    rem = torch.log1p(10*remaining.clamp(0.,1.1))
    assert torch.isfinite(rem).all()
    result = dict(mean=m,scale=s,count=3)
    for j,h in enumerate([.26,.32,.22]):
        torch.manual_seed(542301+j)
        model = Pulse(50)
        goal = (-.5*((t-y[:,None])/h).square()).softmax(1)
        opt = torch.optim.AdamW(model.parameters(),lr=.0025,weight_decay=.025)
        epochs = 20+2*j
        schedule = torch.optim.lr_scheduler.CosineAnnealingLR(opt,epochs)
        for epoch in range(epochs):
            for i in torch.randperm(len(y)).split(192):
                q,b,v = model(z[i]+.02*torch.randn_like(z[i]))
                w = valid[i]
                err = F.cross_entropy(q,goal[i],reduction='none')
                dist = (q.softmax(1).cumsum(1)-goal[i].cumsum(1)).square().mean(1)
                loss = ((err+24.*dist)*w).sum()/w.sum().clamp(min=1.)
                aux = F.smooth_l1_loss(v[:,1],rem[i],beta=.15,reduction='none').mean(1)
                loss += 1.5*F.binary_cross_entropy_with_logits(b[:,0],w)
                loss += 1.2*F.binary_cross_entropy_with_logits(v[:,0],crossed[i])
                loss += 2.*(aux*seen[i]).sum()/seen[i].sum().clamp(min=1.)
                opt.zero_grad()
                loss.backward()
                opt.step()
            schedule.step()
        print('red',j,flush=True)
        result.update({str(j)+k:v.detach().numpy() for k,v in model.state_dict().items()})
    path = ROOT/'huella54.npz'
    np.savez_compressed(path,**result)
    (HERE/'huella.sha256').write_text(sha256(path.read_bytes()).hexdigest()+'  '+path.name+'\n')
    for k in ('curso','anteriores','piloto'):
        with np.load(ROOT/f'campo-{k}.npz') as samples:
            if k!='anteriores':
                assert not set(samples['ids'])&set(hands)
            print(k,len(set(samples['ids'])&set(hands)),flush=True)
            np.savez(ROOT/f'huella-{k}.npz',**predict(samples['image']))

@lru_cache(None)
def nets():
    p = load_weights('huella.sha256')
    models = []
    for j in range(int(p['count'].item())):
        model = Pulse(50)
        model.load_state_dict({k:torch.tensor(p[str(j)+k]) for k in model.state_dict()})
        models.append(model.eval())
    return p,models

@torch.no_grad()
def predict(x):
    p,models = nets()
    z = torch.tensor(((traces(x)-p['mean'])/p['scale']).clip(-5.,5.))
    data = []
    for a in z.split(256):
        post,visible,rem = [torch.stack(items).mean(0).numpy() for items in zip(*[
                (q.softmax(1),b[:,0].sigmoid(),v[:,1]) for q,b,v in [m(a) for m in models]])]
        data.append(dict(profile=post,visible=visible,rem=rem))
    return {k:np.concatenate([a[k] for a in data]) for k in data[0]}

if __name__=='__main__':
    fit()
