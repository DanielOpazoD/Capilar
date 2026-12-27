"""Supervisión de curva, tiempo, destello y concordancia entre iluminaciones."""
import sys,time
from hashlib import sha256
import numpy as np
import torch
from torch.nn import functional as F
from dinamica55 import Phase
from red55 import standard
from objetivos56 import SETS,OLD
from banco56 import ROOT,HERE,verify

NAMES = ('memoria','testigo')
def material(name):
    obs,labels,signals,twins,hands = [],[],[],[],set()
    off = 0
    for k in SETS:
        features = [np.load(OLD/f'campo-{k}.npy')]
        if name=='memoria':
            features.extend([np.load(ROOT/f'{arm}-{k}.npy') for arm in ('retencion','proyeccion')])
        obs.append(np.concatenate(features,2))
        with np.load(ROOT/f'etiquetas-{k}.npz') as a:
            assert not hands.intersection(a['hand'])
            hands.update(a['hand'])
            labels.append(a['y'])
            signals.append(a['signals'])
            links = a['link']
            twins.append(np.where(links<0,-1,links+off))
            off += len(links)
    print('manos',len(hands),'visitas',off,flush=True)
    return np.concatenate(obs),*(torch.from_numpy(np.concatenate(s)) for s in (labels,signals,twins))

def train(name,index):
    assert name in NAMES
    verify()
    torch.set_num_threads(1)
    torch.manual_seed(56052+index)
    begin = time.monotonic()
    a,y,signals,twins = material(name)
    x = a.reshape(-1,a.shape[-1])
    p = dict(mu=x.mean(0,dtype=float).astype('f'),sd=x.std(0,dtype=float).clip(.002).astype('f'))
    inp = standard(a,p)
    t = torch.tensor(a[:,:,0])
    delta = t-y[:,:1]
    target = (-.5*(delta/[.22,.29,.24][index]).square()).softmax(1)
    net = Phase(inp.shape[2])
    opt = torch.optim.AdamW(net.parameters(),lr=.0031,weight_decay=.04)
    epochs = (19,21,17)[index]
    sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt,epochs)
    # Los dos brazos entrenan con idéntica supervisión y orden de videos.
    rng = torch.Generator().manual_seed(56991+index)
    for epoch in range(epochs):
        for ix in torch.randperm(len(t),generator=rng).split(224):
            b = y[ix]
            both = twins[ix]>=0
            linked = twins[ix][both]
            batch = torch.cat([ix,linked])
            scores,aux,u = net(inp[batch])
            prob = scores.softmax(1)
            cdf = prob.cumsum(1)
            n = len(ix)
            truth = target[ix]
            ce = F.cross_entropy(scores[:n],truth,reduction='none')
            gap = (cdf[:n]-truth.cumsum(1)).square().sum(1)
            if len(linked):
                gap[both] += .45*(cdf[:n][both]-cdf[n:].detach()).square().sum(1)
            auxloss = F.binary_cross_entropy_with_logits(aux[:n],b[:,1:4],reduction='none')
            debt = F.smooth_l1_loss(u[:n,:,0].sigmoid(),signals[ix,:,0],beta=.06,reduction='none').mean(1)
            pulse = F.binary_cross_entropy_with_logits(u[:n,:,1],signals[ix,:,1],reduction='none').mean(1)
            loss = (b[:,1]*(1.+.52*b[:,2])*(ce+.52*gap)+1.35*auxloss[:,0]+.44*auxloss[:,1]+
                    .23*auxloss[:,2]+4.*b[:,4]*debt+.48*b[:,5]*pulse)
            opt.zero_grad(set_to_none=True)
            (loss*b[:,6].sqrt()).mean().backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(),1.45)
            opt.step()
        sch.step()
        if epoch%3==0 or epoch==epochs-1:
            print(name,index,epoch,round(time.monotonic()-begin,1),flush=True)
    p.update({k:v.detach().numpy() for k,v in net.state_dict().items()})
    np.savez(ROOT/f'{name}-{index}.npz',**p)

def pack(name,count):
    weights = dict(count=count)
    for i in range(count):
        with np.load(ROOT/f'{name}-{i}.npz') as f:
            for k,v in f.items():
                if k in ('mu','sd'):
                    assert i==0 or np.array_equal(weights[k],v)
                    weights[k] = v
                else:
                    weights[str(i)+k] = v
    path = ROOT/f'{name}.npz'
    np.savez_compressed(path,**weights)
    (HERE/(name+'.sha256')).write_text(sha256(path.read_bytes()).hexdigest()+'  '+path.name+'\n')

if __name__=='__main__':
    if sys.argv[1]=='pack':
        for name in NAMES:
            pack(name,int(sys.argv[2]))
    else:
        train(sys.argv[1],int(sys.argv[2]))
