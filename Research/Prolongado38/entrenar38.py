"""Formación disjunta, sin datos ni tiempos verdaderos del examen."""
import time
import numpy as np
import torch
from datos38 import BANKS
from fraccion38 import ROOT, Clock, SEEDS, loss, resample, AXIS


def prepare(device):
    arrays = []
    for b in BANKS:
        with np.load(ROOT/'alumnos'/(b+'.npz')) as f:
            n = len(AXIS)-f['z'].shape[1]
            v = [np.pad(f[k],[(0,0),(0,n)]+([(0,0)] if k=='z' else [])) for k in ('z','m','d')]
            arrays.append([*v,f['t']])
    size = len(arrays[-1][-1])
    z,m,d,t = [np.concatenate(v).astype('f') for v in zip(*arrays)]
    del arrays
    visible = z[m>.5]
    mu = visible.mean(0,dtype=float).astype('f')
    sd = visible.std(0,dtype=float).astype('f').clip(.002)
    z = np.clip((z-mu)/sd,-6.,6.)*m[:,:,None]
    print(len(z),size,len(mu),device,flush=True)
    return [torch.from_numpy(v).to(device) for v in (z,m,d,t)],torch.tensor(mu),torch.tensor(sd),size


def train(arrays,mu,sd,size,seed,dev,epochs=24):
    dest = ROOT/'pesos'/f'fraccion-{seed}.pt'
    if dest.exists():
        return
    rng = np.random.default_rng(seed)
    torch.manual_seed(seed)
    z,m,d,t = arrays
    net = Clock(len(mu)).to(dev)
    opt = torch.optim.AdamW(net.parameters(),lr=.003,weight_decay=.017)
    schedule = torch.optim.lr_scheduler.CosineAnnealingLR(opt,epochs,eta_min=.00012)
    last = (m*net.axis).amax(1)
    start = time.monotonic()
    for epoch in range(epochs):
        # Dar a las grabaciones largas un peso suficiente sin usarlas para la selección.
        ids = np.r_[np.arange(len(z)),np.tile(np.arange(len(z)-size,len(z)),4)]
        rng.shuffle(ids)
        for i in range(0,len(ids),176):
            batch = ids[i:i+176]
            n = len(batch)
            index = torch.as_tensor(np.tile(batch,2),device=dev)
            ratio = np.r_[rng.uniform(.35,.82,n),rng.uniform(.78,1.02,n)]
            limit = (last[index]*torch.tensor(ratio,dtype=torch.float32,device=dev)).clamp_min(3.5)
            inp = torch.cat([z[index],d[index,:,None]],2)
            a,mask,end = resample(inp,m[index],limit,net.axis,net.fraction)
            x = a[:,:,:-1]
            x = (x*(1.+.035*torch.randn_like(x[:,:1]))+.011*torch.randn_like(x))*mask[:,:,None]
            opt.zero_grad(set_to_none=True)
            v = loss(net,x,mask,a[:,:,-1],end,t[index])
            v.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(),2.)
            opt.step()
        schedule.step()
        if epoch%5==0 or epoch==epochs-1:
            print(seed,epoch+1,float(v.detach()),round(time.monotonic()-start,1),flush=True)
    if not torch.isfinite(v).item():
        raise ValueError('Pérdida no finita')
    torch.save(dict(seed=seed,mu=mu,sd=sd,state=net.cpu().state_dict()),dest.with_suffix('.part'))
    dest.with_suffix('.part').replace(dest)


if __name__=='__main__':
    torch.set_num_threads(2)
    (ROOT/'pesos').mkdir(exist_ok=True)
    device = 'mps' if torch.backends.mps.is_available() else 'cpu'
    data = prepare(device)
    for s in SEEDS:
        train(*data,s,device)
