"""Aprendizaje conjunto de desfase temporal, pares, acierto y pausa visible."""
import time,sys
import numpy as np
import torch
from torch.nn import functional as F
from hashlib import sha256
from banco54 import ROOT,HERE
from aprender54 import material,load
from comparar54 import labels
from arbitro54 import GRID,Judge,matrices,standard,inputs,infer,BASE

def train(d,raw,fold,seed,epoch):
    train = np.flatnonzero(d['ok']&(d['fold']!=fold))
    torch.manual_seed(seed)
    p = standard(raw,train)
    x = inputs(raw,p)
    label,hit,_ = labels(d)
    y = torch.tensor(d['y']-d['times'][:,BASE],dtype=torch.float32)
    diffs = torch.tensor(GRID)[None,:]-y[:,None]
    reference = (-.5*(diffs/.235).square()).softmax(1)
    flags = torch.tensor(np.c_[d['pause'],hit[:,BASE]],dtype=torch.float32)
    pair = torch.tensor(label,dtype=torch.float32)
    weight = torch.tensor(d['weight'],dtype=torch.float32)
    net = Judge()
    optim = torch.optim.AdamW(net.parameters(),lr=.0027,weight_decay=.045)
    decay = torch.optim.lr_scheduler.CosineAnnealingLR(optim,epoch)
    for ep in range(epoch):
        net.train()
        for j in torch.randperm(len(train)).split(192):
            ids = train[j.numpy()]
            a,b,c = [v[ids] for v in x]
            q,h,t = net(a+.022*torch.randn_like(a),b,c)
            truth = reference[ids]
            w = weight[ids]
            distance = (q.softmax(1).cumsum(1)-truth.cumsum(1)).square().sum(1)
            ent = F.cross_entropy(q,truth,reduction='none')
            aux = F.binary_cross_entropy_with_logits(h,flags[ids],reduction='none').mean(1)
            contrast = F.smooth_l1_loss(t,pair[ids],beta=.40,reduction='none').mean((1,2))
            loss = ((.35*ent+.37*distance+.85*aux+2.8*contrast)*w).sum()/w.sum()
            optim.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(),1.5)
            optim.step()
        decay.step()
    return net.eval(),p,x

def main():
    torch.set_num_threads(1)
    d = material()
    raw = matrices(d)
    out = {}
    start = time.monotonic()
    for fold in range(6):
        nets = []
        for i,ep in enumerate([19,24] if fold<5 else [19,24,18,22,20]):
            net,p,x = train(d,raw,fold,54271+13*i+fold,ep)
            nets.append(net)
            print(fold,i,round(time.monotonic()-start,2),flush=True)
        if fold<5:
            use = np.where(d['fold']==fold)[0]
            with torch.no_grad():
                parts = [infer(x,u,nets) for u in np.array_split(use,8)]
            for k in parts[0]:
                v = np.concatenate([i[k] for i in parts])
                if k not in out:
                    out[k] = np.empty((len(d['y']),*v.shape[1:]),dtype=v.dtype)
                out[k][use] = v
        if fold==4:
            np.savez(ROOT/'red-oof.npz',**out)
    for j,net in enumerate(nets):
        p.update({str(j)+k:t.detach().numpy() for k,t in net.state_dict().items()})
    path = ROOT/'red54.npz'
    np.savez_compressed(path,count=len(nets),**p)
    (HERE/'red.sha256').write_text(sha256(path.read_bytes()).hexdigest()+'  '+path.name+'\n')
    from arbitro54 import predict
    np.savez(ROOT/'red-piloto.npz',**predict(load('piloto')))

if __name__=='__main__':
    main()
