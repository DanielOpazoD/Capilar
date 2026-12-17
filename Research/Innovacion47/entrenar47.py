"""Semillas fijas. Cuatro redes sobre material anterior. Ningún acceso al examen."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import os,time
import torch
import numpy as np
from banco47 import ROOT
from ciclo47 import Cycle,objective,batch,restore,MEMBERS

def fit(i):
    torch.manual_seed(47021+i)
    torch.set_num_threads(1)
    rng = np.random.default_rng(4799+i)
    with np.load(ROOT/'curso.npz',allow_pickle=False) as d:
        x,y,guard,issued,labels = [torch.from_numpy(d[k]) for k in ('x','y','guard','issued','labels')]
        seed = d['g']
    # Separar las manos completas de la monitorización interna.
    indices = np.flatnonzero(seed%11!=0)
    check = np.flatnonzero(seed%11==0)
    net = Cycle()
    opt = torch.optim.AdamW(net.parameters(),lr=.003,weight_decay=.012)
    start = time.monotonic()
    log = []
    for epoch in range(30):
        if epoch in (16,24,28):
            opt.param_groups[0]['lr'] *= .40
        net.train()
        for ids in np.array_split(rng.permutation(indices),27):
            pred = net(x[ids],y[ids],issued[ids],guard[ids])
            loss = objective(pred,y[ids],issued[ids],labels[ids])
            opt.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(),2.)
            opt.step()
        if epoch in (0,4,9,15,23,29):
            net.eval()
            with torch.no_grad():
                a = net(x[check],y[check],issued[check],guard[check])
                value = float(objective(a,y[check],issued[check],labels[check]))
                assert np.isfinite(value)
                print(i,epoch,value,round(time.monotonic()-start,1),flush=True)
    dest = ROOT/f'ciclo{i}.npz'
    np.savez(dest,**{k:v.detach().cpu().numpy() for k,v in net.state_dict().items()})
    return sha256(dest.read_bytes()).hexdigest()+'  '+dest.name

def cache():
    torch.set_num_threads(2)
    models = [restore(ROOT/f'ciclo{i}.npz') for i in range(MEMBERS)]
    with np.load(ROOT/'desarrollo.npz',allow_pickle=False) as d:
        packets = {k:d[k] for k in ('x','y','issued','guard')}
    for blind in (False,True):
        groups = [batch({k:v[a:a+64] for k,v in packets.items()},models,blind)
                   for a in range(0,len(packets['x']),64)]
        np.savez(ROOT/('sin.npz' if blind else 'con.npz'),
                 **{k:np.concatenate([g[k] for g in groups]) for k in groups[0]})

if __name__=='__main__':
    with ProcessPoolExecutor(int(os.getenv('WORKERS','4'))) as pool:
        hashes = list(pool.map(fit,range(MEMBERS)))
    (ROOT/'pesos.sha256').write_text('\n'.join(hashes)+'\n')
    cache()
