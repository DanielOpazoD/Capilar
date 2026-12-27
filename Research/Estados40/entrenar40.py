"""Formación de tres estimadores. Las máscaras se aplican antes de interpolar cada prefijo."""
import os
import time
import json
import numpy as np
import torch
from torch.nn import functional as F
from red40 import States,SEEDS,ROOT,resample
from aprender40 import TRAIN
from observar39 import save


def load(device):
    arrays,report = [],{}
    groups = set()
    for name in TRAIN:
        with np.load(ROOT/(name+'.npz'),allow_pickle=False) as a:
            hands = set(a['family'].tolist())
            assert not hands.intersection(groups)
            groups.update(hands)
            report[name] = dict(hands=len(hands),clips=len(a['t']),controls=int(a['empty'].sum()),
                                incomplete=int((a['t']==0.).sum()-a['empty'].sum()))
            arrays.append([a[k] for k in ('z','mask','d','before','t','empty')])
    z,m,d,b,t,e = [np.concatenate(xs) for xs in zip(*arrays,strict=True)]
    visible = z[m>.5]
    mu = visible.mean(0,dtype=float).astype('f')
    sd = visible.std(0,dtype=float).astype('f').clip(.002)
    z = ((z-mu)/sd).clip(-6.,6.)*m[:,:,None]
    assert np.isfinite(z).all()
    save(ROOT/'formacion.json',report)
    print(report,flush=True)
    return [torch.as_tensor(x,device=device) for x in (z,m,d,b,t,e)],torch.tensor(mu),torch.tensor(sd)


def loss(net,x,m,end,d,previous,t,empty):
    state,loc,logd,post = net(x,m,end)
    at = end[:,None]*net.at
    # El valor final y el cambio de dos segundos definen el estado de este prefijo.
    last = d[:,-1]
    stalled = (previous-last<=.01)&(end>=2.)
    classes = torch.where(empty>.5,3,torch.where(last<=.10,1,stalled.long()*2))
    ce = F.cross_entropy(state,classes)
    meaningful = (1.-empty[:,None])*m
    def avg(a,w):
        return (a*w).sum()/w.sum().clamp_min(1.)
    # El objetivo auxiliar de paso depende del déficit presente en cada muestra.
    crossing = F.binary_cross_entropy_with_logits(post,((.1-d)/.005).sigmoid(),reduction='none')
    debt = F.smooth_l1_loss(logd,d.clamp(.002,1.).log(),beta=.20,reduction='none')
    weight = meaningful*(.40+torch.exp(-.5*((d-.1)/.08).square()))
    valid = (t>0.)*(t<=end)
    target = (-.5*((at-t[:,None])/.24).square()).softmax(1)
    fit = -(target*loc.log_softmax(1)).sum(1)
    center = (loc.softmax(1)*at).sum(1)
    time_err = F.smooth_l1_loss(center,t,beta=.30,reduction='none')
    # Dos prefijos de la misma trayectoria. No equiparar el antes y el después de un cruce.
    a,b = center.chunk(2)
    stable = avg(F.smooth_l1_loss(a,b,beta=.30,reduction='none'),valid.reshape(2,-1).all(0))
    return 1.25*ce + avg(.5*debt+.8*crossing,weight) + avg(.72*fit+.45*time_err,valid) + .14*stable


def train(arrays,mu,sd,seed,device,epochs=40):
    path = ROOT/'pesos'/f'estado-{seed}.pt'
    if path.exists():
        return
    rng = np.random.default_rng(seed)
    torch.manual_seed(seed)
    z,m,d,b,t,empty = arrays
    net = States(len(mu)).to(device)
    opt = torch.optim.AdamW(net.parameters(),lr=.003,weight_decay=.018)
    schedule = torch.optim.lr_scheduler.CosineAnnealingLR(opt,epochs,eta_min=.00010)
    last = (net.axis*m).amax(1)
    hard = np.flatnonzero(t.cpu().numpy()==0.)
    start = time.monotonic()
    for epoch in range(epochs):
        ids = np.r_[np.arange(len(t)),hard,hard]
        rng.shuffle(ids)
        for i in range(0,len(ids),128):
            batch = ids[i:i+128]
            idx = torch.as_tensor(np.tile(batch,2),device=device)
            n = len(batch)
            u = np.r_[rng.uniform(.15,.86,n),rng.uniform(.55,1.04,n)]
            # Ventanas aleatorias y otras cercanas al cruce solo durante formación.
            limit = last[idx]*torch.as_tensor(u,dtype=torch.float32,device=device)
            align = torch.as_tensor(rng.random(2*n)<.35,device=device)
            offset = torch.as_tensor(rng.uniform(-2.,6.,2*n),device=device,dtype=torch.float32)
            limit = torch.where(align&(t[idx]>0.),t[idx]+offset,limit).clamp_min(3.)
            y,mask,end = resample(torch.cat((z[idx],d[idx,:,None],b[idx,:,None]),2),
                                  m[idx],limit,net.axis,net.at)
            x = y[:,:,:-2]
            x = (x*(1.+.03*torch.randn_like(x[:,:1]))+.012*torch.randn_like(x))*mask[:,:,None]
            opt.zero_grad(set_to_none=True)
            v = loss(net,x,mask,end,y[:,:,-2],y[:,-1,-1],t[idx],empty[idx])
            v.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(),2.)
            opt.step()
        schedule.step()
        if epoch%8==0 or epoch+1==epochs:
            print(seed,epoch+1,round(float(v.detach()),4),round(time.monotonic()-start,1),flush=True)
    if not torch.isfinite(v).item():
        raise ValueError('Pérdida no finita')
    torch.save(dict(seed=seed,mu=mu,sd=sd,state=net.cpu().state_dict()),path.with_suffix('.part'))
    path.with_suffix('.part').replace(path)


if __name__=='__main__':
    if (ROOT/'politica.json').is_file():
        raise FileExistsError('La política ya está fijada')
    torch.set_num_threads(2)
    (ROOT/'pesos').mkdir(exist_ok=True)
    device = os.getenv('DEVICE','mps' if torch.backends.mps.is_available() else 'cpu')
    dataset = load(device)
    for seed in SEEDS:
        train(*dataset,seed,device)
