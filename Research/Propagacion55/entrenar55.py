"""Entrenamiento reproducible. La evaluación actual y la calibración posterior quedan fuera."""
import numpy as np
import torch
from torch.nn import functional as F
from hashlib import sha256
import sys,json,time
from red55 import Clock,ROOT,HERE,BASE,TOTAL,standard
from banco55 import verify

SOURCES = ('curso','anteriores','frentes','base')
def material(names):
    x,y,used = [],[],set()
    for k in names:
        with np.load(ROOT/f'{k}.npz') as a:
            rows = json.loads(str(a['labels']))
        hands = {t[0] for t in rows}
        assert not hands.intersection(used)
        used.update(hands)
        if k=='desarrollo':
            continue
        x.append(np.load(ROOT/f'campo-{k}.npy'))
        for hand,key,at,ix,t,ok,restart,light,fam,dt,count in rows:
            w = dict(base=.52,curso=1.32,frentes=1.22,anteriores=1.)[k]
            y.append([t,ok,restart,light,w/np.sqrt(count),float(fam in ('parcial','frontera','activo'))])
    return np.concatenate(x),torch.tensor(y,dtype=torch.float32)

def learn(x,t,y,seed,epochs):
    torch.manual_seed(seed)
    model = Clock(x.shape[2])
    opt = torch.optim.AdamW(model.parameters(),lr=.0035,weight_decay=.04)
    schedule = torch.optim.lr_scheduler.CosineAnnealingLR(opt,epochs)
    err = abs(t-y[:,:1])
    target = (-.5*(err/.235).square()).softmax(1)
    for ep in range(epochs):
        for ix in torch.randperm(len(y)).split(256):
            b = y[ix]
            q,s = model(x[ix])
            p = q.softmax(1)
            truth = target[ix]
            ent = F.cross_entropy(q,truth,reduction='none')
            distance = (p.cumsum(1)-truth.cumsum(1)).square().sum(1)
            aux = F.binary_cross_entropy_with_logits(s,b[:,1:4],reduction='none')
            loss = b[:,1]*(.48*ent+.37*distance)+aux[:,0]*(1.2+.42*b[:,5])+.34*aux[:,1]+.15*aux[:,2]
            opt.zero_grad(set_to_none=True)
            (loss*b[:,4]).mean().backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(),1.8)
            opt.step()
        schedule.step()
        if ep in (0,4,9,epochs-1):
            print(seed,ep,round(time.monotonic()-START,1),flush=True)
    return model

def train(name):
    verify()
    torch.set_num_threads(1)
    a,b = material((*SOURCES,'desarrollo'))
    n = {'espacio':TOTAL,'temporal':BASE}[name]
    flat = a[:,:,:n].reshape(-1,n)
    p = dict(mu=flat.mean(0,dtype=float).astype('f'),sd=flat.std(0,dtype=float).clip(.002).astype('f'))
    x = standard(a,p)
    t = torch.tensor(a[:,:,0])
    print(name,x.shape,int(b[:,1].sum()),flush=True)
    for i,epochs in enumerate((23,26,21)):
        net = learn(x,t,b,5581+i*71,epochs)
        p.update({str(i)+k:v.detach().numpy() for k,v in net.state_dict().items()})
    path = ROOT/f'{name}.npz'
    np.savez_compressed(path,count=i+1,**p)
    (HERE/(name+'.sha256')).write_text(sha256(path.read_bytes()).hexdigest()+'  '+path.name+'\n')

if __name__=='__main__':
    START = time.monotonic()
    train(sys.argv[1])
