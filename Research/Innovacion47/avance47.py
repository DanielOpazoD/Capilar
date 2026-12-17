"""Estimación prospectiva de cambios simulados. Ninguna salida autoriza un T90."""
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
from banco47 import ROOT,HERE
from ciclo47 import History,batch,models
from senal47 import TICKS,LAGS

class Advance(nn.Module):
    def __init__(self,clock):
        super().__init__()
        self.net = History(4 if clock else 65,32,(1,2,4,8,16,32))
        self.head = nn.Linear(32,7)

    def forward(self,x):
        out = self.head(self.net(x))
        # Tres incrementos no negativos. La cuarta clase de tiempo agrupa
        # todo lo que no cruza en los próximos cuatro segundos.
        advance = (.05*F.softplus(out[...,:3])).cumsum(-1).clamp(max=1.)
        crossing = F.softmax(out[...,3:],-1)[...,:3].cumsum(-1)
        return advance,crossing

def features(x,detail,clock):
    if clock:
        return x[...,24:28]
    residual = detail[...,3].clip(-4.,4.).reshape(x.shape[:-1]+(12,))
    return np.concatenate([x,residual],axis=-1)

def fit(clock):
    torch.set_num_threads(1)
    torch.manual_seed(47368)
    rng = np.random.default_rng(47368)
    with np.load(ROOT/'curso.npz',allow_pickle=False) as d:
        ids = d['g']%11!=0
        q = {k:d[k][ids] for k in ('x','y','issued','guard','labels')}
    if not clock:
        detail = np.concatenate([batch({k:q[k][a:a+48] for k in ('x','y','issued','guard')},
                                        models())['detail'] for a in range(0,len(q['x']),48)])
    else:
        detail = None
    x = torch.from_numpy(features(q['x'],detail,clock))
    labels = torch.from_numpy(q['labels'])
    issued = torch.from_numpy(q['issued'])
    targets = []
    for n in LAGS:
        # La edad del archivo y el inicio verdadero solo intervienen en las etiquetas.
        future = torch.roll(labels,-n,1)
        valid = issued&torch.roll(issued,-n,1)
        valid[:,-n:] = False
        targets.append(torch.stack([(labels[...,0]-future[...,0]).clamp(0.,1.),
                    (future[...,2]-labels[...,2]).clamp(0.,1.),valid.float()],dim=-1))
    y = torch.stack(targets,2)
    net = Advance(clock)
    opt = torch.optim.AdamW(net.parameters(),lr=.003,weight_decay=.012)
    for epoch in range(23):
        if epoch in (14,19,21):
            opt.param_groups[0]['lr'] *= .4
        for i in np.array_split(rng.permutation(len(x)),28):
            u,p = net(x[i])
            change,event,valid = y[i].unbind(-1)
            error = ((u-change)**2+1.e-5).sqrt()
            ce = F.binary_cross_entropy(p.clamp(1.e-6,1.-1.e-6),event,reduction='none')
            loss = ((8.*error+ce+(p-event)**2)*valid).sum()/valid.sum().clamp(min=1.)
            opt.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(),2.)
            opt.step()
        if epoch%5==0:
            print('edad' if clock else 'señal',epoch,float(loss.detach()),flush=True)
    path = ROOT/('edad47.npz' if clock else 'avance47.npz')
    np.savez(path,**{k:v.detach().numpy() for k,v in net.state_dict().items()})
    return sha256(path.read_bytes()).hexdigest()+'  '+path.name

@lru_cache(None)
def readers():
    out = []
    for clock,line in enumerate((HERE/'avance.sha256').read_text().splitlines()):
        digest,name = line.split()
        path = ROOT/name
        assert sha256(path.read_bytes()).hexdigest()==digest
        net = Advance(bool(clock))
        with np.load(path,allow_pickle=False) as d:
            net.load_state_dict({k:torch.from_numpy(d[k]) for k in d.files})
        out.append(net.eval())
    assert len(out)==2
    return out

@torch.inference_mode()
def predict_advance(s,p):
    if not s:
        return []
    pred = []
    for i,m in enumerate(readers()):
        x = features(s['x'],p['detail'],i==1)
        a,b = m(torch.from_numpy(x[None]))
        pred.append((a[0].numpy(),b[0].numpy()))
    return [dict(at=float(TICKS[i]),future={str(n//2):dict(due=float(TICKS[i]+n/2),
          points=[float(100*a[i,j]) for a,_ in pred],crossing=[float(b[i,j]) for _,b in pred])
          for j,n in enumerate(LAGS)}) for i in np.flatnonzero(s['issued'])]

if __name__=='__main__':
    with ProcessPoolExecutor(2) as pool:
        hashes = list(pool.map(fit,[False,True]))
    (ROOT/'avance.sha256').write_text('\n'.join(hashes)+'\n')
