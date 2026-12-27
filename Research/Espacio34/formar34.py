"""Formación conjunta por video y por parejas de la misma escena. Sin leer exámenes."""
import json
import time
import sys
from collections import defaultdict

import numpy as np
import torch
from torch.nn import functional as F

from formar33 import truth as truth33
from simular33 import deficit
from rejilla34 import ROOT,inputs,source
from red34 import ARMS,SEEDS,Field,transform,scaled,distribution,cost

TRAIN=('forma30','curso','aprende','contraste','aula')


def targets(bank,keys,hashes,x):
    if bank not in TRAIN:
        raise ValueError('Partición no permitida para entrenamiento')
    source_rows={r['key']:r for r in map(json.loads,(source(bank)/'truth.jsonl').read_text().splitlines())}
    rows=[source_rows[k] for k in keys]
    if any(r.get('sha256',r.get('hash'))!=d for r,d in zip(rows,hashes,strict=True)):
        raise ValueError('Cambió el archivo de entrenamiento')
    axis=x[:,:,-1]
    if bank in ('forma30','curso','aprende'):
        t,curves=truth33(bank,rows,axis)
    else:
        t=np.asarray([r['T'] or 0. for r in rows],'f')
        curves=np.stack([deficit(a,r) for a,r in zip(axis,rows,strict=True)]).astype('f')
    return t,curves,rows


def collect():
    records=[]
    pairs=[]
    for bank in TRAIN:
        keys,hashes,x=inputs(bank)
        t,curves,rows=targets(bank,keys,hashes,x)
        groups=defaultdict(list)
        start=sum(len(z[0]) for z in records)
        for i,r in enumerate(rows):
            if t[i]>0:
                groups[r.get('group',r.get('seed'))].append(i)
        for group in groups.values():
            for i in group:
                for j in group:
                    if i>=j:
                        continue
                    if bank=='forma30' and rows[i]['lit']!=rows[j]['lit'] and t[i]!=t[j]:
                        continue
                    if bank=='contraste' and (rows[i]['kind']=='medio' or rows[j]['kind']=='medio'):
                        continue
                    if bank in ('aula','aprende') and not (rows[i]['common'] and rows[j]['common']):
                        continue
                    pairs.append([start+i,start+j])
        print(bank,len(x),int(sum(t>0)),flush=True)
        records.append((x,t,curves))
    return (*[np.concatenate(z) for z in zip(*records,strict=True)],np.asarray(pairs))


def prepare(data,arm,dev):
    x,t,curve,pairs=data
    g,v=map(torch.from_numpy,transform(x,arm))
    def scale(a):
        q=a.reshape(-1,a.shape[-1])
        return q.mean(0),q.std(0).clamp_min(.002)
    stats=(*scale(g),*scale(v))
    dims=(g.shape[-1],v.shape[-1])
    a,b=scaled(g,v,stats)
    sub=[a,b,torch.from_numpy(x[:,:,-1].copy()),torch.from_numpy(x[:,:,-2].copy()),
         torch.from_numpy(t),torch.from_numpy(curve)]
    return [z.to(dev) for z in sub],stats,dims,pairs


def learn(arm,seed,data,dev,epochs=18,ordinary=None):
    dest=ROOT/'pesos'/f'{arm}-{seed}.pt'
    if dest.is_file():
        return
    (g,v,axis,valid,t,curves),stats,dims,pairs=data
    rng=np.random.default_rng(seed)
    torch.manual_seed(seed)
    net=Field(*dims,dynamic=arm!='fijo').to(dev)
    opt=torch.optim.AdamW(net.parameters(),lr=.0033,weight_decay=.015)
    schedule=torch.optim.lr_scheduler.CosineAnnealingLR(opt,epochs,eta_min=.00014)
    n=len(g) if ordinary is None else ordinary
    bs=160
    seen=time.monotonic()
    print(arm,seed,n,'parámetros',sum(p.numel() for p in net.parameters()),dev,flush=True)
    for epoch in range(epochs):
        order=rng.permutation(n)
        for k in range(0,n,bs):
            j=order[k:k+bs]
            if len(j)<bs:
                j=np.r_[j,order[:bs-len(j)]]
            if arm=='estable':
                # Los gemelos solo entran emparejados. El presupuesto por época no cambia.
                link=pairs[rng.integers(0,len(pairs),size=20)]
                j=np.r_[j[:-40],link[:,0],link[:,1]]
            if arm=='parejas':
                # Las dos predicciones se calculan por separado. No se revela el delta al lector.
                link=pairs[rng.integers(0,len(pairs),size=32)]
                j=np.r_[j[:-64],link[:,0],link[:,1]]
            ids=torch.as_tensor(j,device=dev)
            glob=g[ids]
            maps=v[ids]
            a=glob*(1.+.025*torch.randn_like(glob[:,:1]))+.008*torch.randn_like(glob)
            b=maps*(1.+.025*torch.randn_like(maps[:,:1,:1]))+.010*torch.randn_like(maps)
            opt.zero_grad(set_to_none=True)
            res,gate,focus=net(a,b,valid[ids])
            time_axis=axis[ids]
            ref=t[ids]
            loss=cost(res,gate,time_axis,ref,curves[ids])
            if arm=='parejas':
                error=distribution(res,time_axis)[0]-ref
                delta=error[-32:]-error[-64:-32]
                loss=loss+.45*F.smooth_l1_loss(delta,torch.zeros_like(delta),beta=.32)
            if arm=='estable':
                pred=distribution(res,time_axis)[0]
                loss=loss+.85*F.smooth_l1_loss(pred[-20:],pred[-40:-20],beta=.18)
            # Evitar saltos oportunistas de sitio para las variantes adaptativas.
            loss=loss+.018*(focus[:,1:]-focus[:,:-1]).abs().sum(2).mean()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(),2.)
            opt.step()
        schedule.step()
        if epoch in (0,4,9,epochs-1):
            print(arm,seed,epoch+1,round(float(loss.detach()),4),round(time.monotonic()-seen,2),flush=True)
    if not np.isfinite(float(loss.detach())):
        raise ValueError('Pérdida no finita')
    dest.parent.mkdir(exist_ok=True)
    temp=dest.with_suffix('.part')
    torch.save(dict(state=net.cpu().state_dict(),stats=stats,dims=dims,epochs=epochs,seed=seed),temp)
    temp.replace(dest)


if __name__=='__main__':
    torch.set_num_threads(3)
    device='mps' if torch.backends.mps.is_available() else 'cpu'
    data=collect()
    for arm in (sys.argv[1:] or ARMS):
        if arm not in ARMS:
            raise ValueError("Brazo principal desconocido")
        if all((ROOT/'pesos'/f'{arm}-{s}.pt').exists() for s in SEEDS):
            continue
        start=time.monotonic()
        batch=prepare(data,arm,device)
        print('preparado',arm,round(time.monotonic()-start,1),flush=True)
        for seed in SEEDS:
            learn(arm,seed,batch,device)
        del batch
        if device=='mps':
            torch.mps.empty_cache()
