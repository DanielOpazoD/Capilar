"""Sonda de capas temporales. No se integra en el lector de video."""
import json,sys,time
from pathlib import Path
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
from banco59 import ROOT,HERE,pool_init,save
from historico59 import observations,read
from campo58 import INNER

MODES = ('tiempo','plano','temporal','luz','oculto')

def prepare(k):
    z = observations(k)
    a,b,u = z['a'],z['b'],z['u']
    if k=='58':
        rows = read(k)
        assert [r['key'] for r in rows]==z['keys'].tolist()
        g = np.array([[r['seed'],r['T'] or 0.,bool(r['T'] and r['T']+r['start']<=p[1]+1.e-7),0.,r['spec']]
                      for r,p in zip(rows,u,strict=True)])
    else:
        with np.load(ROOT/f'verdad-{k}.npz') as truth:
            assert np.array_equal(z['keys'],truth['keys'])
            g = truth['g']
    # Solo estadísticas contemporáneas. El grupo de luz no recibe el pulpejo.
    q = 100.*np.log((a.astype('f')/65535.).clip(.025,.98))
    c = q[...,2]+.45*q[...,1]-1.45*q[...,0]
    p = c[:,:,:25]
    r = q[...,0]
    x = np.stack([p[:,:,INNER].mean(2),p[:,:,~INNER].mean(2),p.std(2),
         c[:,:,25:50].mean(2),r[:,:,:25].mean(2),r[:,:,:25].std(2),b[:,:,2],b[:,:,3],
         np.median(c[:,:,50:68],2),np.median(c[:,:,68:],2),np.median(r[:,:,50:],2),
         r[:,:,50:].std(2)],2)
    return np.concatenate([x,b[:,:,:1]],2).astype('f'),g

class Block(nn.Module):
    def __init__(self,d):
        super().__init__()
        self.d = d
        self.conv = nn.Conv1d(32,32,3,dilation=d)
        self.norm = nn.LayerNorm(32)
    def forward(self,x):
        h = self.conv(F.pad(x,(2*self.d,0)))
        return x+F.silu(self.norm(h.transpose(1,2)).transpose(1,2))

class Probe(nn.Module):
    def __init__(self,kind):
        super().__init__()
        self.kind = kind
        if kind in ('tiempo','plano'):
            self.model = nn.Sequential(nn.Flatten(),nn.Linear(46*(2 if kind=='tiempo' else 14),26),
                                 nn.SiLU(),nn.Linear(26,32),nn.SiLU())
        else:
            self.model = nn.Sequential(nn.Conv1d(14,32,1),nn.SiLU())
            self.temporal = nn.Sequential(*(Block(d) for d in [1,2,4,8,16]))
            if kind in ('luz','oculto'):
                self.gate = nn.Conv1d(4,64,1)
        self.out = nn.Linear(32,2)
    def forward(self,x,masked):
        # El tiempo sigue disponible mientras se oculta la imagen.
        x = torch.cat([x[:,:,:12]*~masked,x[:,:,12:],masked.float()],2)
        if self.kind in ('tiempo','plano'):
            h = self.model(x if self.kind=='plano' else x[:,:,-2:])
        else:
            h = self.model(x.transpose(1,2))
            if hasattr(self,'gate'):
                a,b = self.gate(x[:,:,8:12].transpose(1,2)).chunk(2,dim=1)
                h = (1.+.5*torch.tanh(a))*h+b
            h = self.temporal(h)[:,:,-1]
        o = self.out(h)
        return o[:,0],10.*o[:,1].sigmoid()

def evaluate(pred,y):
    p,t,ph,th = pred.T
    ok = y[:,2]>0
    target = y[ok,1]
    a,b = t[ok],th[ok]
    return dict(n=len(p),cruces=int(ok.sum()),brier=float(np.mean((p-y[:,2])**2)),
        oculto_brier=float(np.mean((ph-y[:,2])**2)),mae=float(np.mean(abs(a-target))),
        aciertos=int((abs(a-target)<.5).sum()),oculto_mae=float(np.mean(abs(b-target))),
        cambio=float(np.mean(abs(a-b))),oculto_aciertos=int((abs(b-target)<.5).sum()))

def run(kind,seed,tr,te):
    torch.manual_seed(seed)
    net = Probe(kind)
    x,t,y = tr
    opt = torch.optim.AdamW(net.parameters(),lr=.002)
    schedule = torch.optim.lr_scheduler.CosineAnnealingLR(opt,14)
    for epoch in range(14):
        net.train()
        for j in torch.randperm(len(x)).split(192):
            delay = torch.rand(len(j),1,1)*.8 if kind=='oculto' else 0.
            m = t[j]<delay
            p,v = net(x[j],m)
            loss = F.binary_cross_entropy_with_logits(p,y[j,2])
            use = y[j,2]>0
            loss += .45*F.smooth_l1_loss(v[use],y[j,1][use],beta=.35)
            opt.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(),3.)
            opt.step()
        schedule.step()
    net.eval()
    with torch.no_grad():
        out = []
        for xx,tt,yy in te:
            parts = []
            for a,h in zip(xx.split(192),tt.split(192)):
                p,v = net(a,h<0.)
                ph,vh = net(a,h<.60)
                parts.append(torch.stack([p.sigmoid(),v,ph.sigmoid(),vh],1).numpy())
            out.append(np.concatenate(parts))
    return out,sum(p.numel() for p in net.parameters())

def main():
    pool_init()
    torch.set_num_threads(2)
    d = [prepare(k) for k in ('55','56','57','58')]
    assert len(set(np.concatenate([g[:,0] for _,g in d])))==sum(len(set(g[:,0])) for _,g in d)
    x,y = [np.concatenate(col) for col in zip(*d[:2])]
    m = x.mean((0,1),dtype=float)
    s = x.std((0,1),dtype=float).clip(.001)
    def unit(x,y):
        return [torch.as_tensor(a,dtype=torch.float32) for a in
              (((x-m)/s).clip(-6.,6.),x[:,:,12:]-x[:,:1,12:],y)]
    tr = unit(x,y)
    te = [unit(*pair) for pair in d[2:]]
    result = {}
    clock = time.monotonic()
    for kind in MODES:
        repeats = []
        for seed in [59001,59002]:
            a,n = run(kind,seed,tr,te)
            repeats.append(a)
            print(kind,seed,n,round(time.monotonic()-clock),flush=True)
        out = dict(parametros=n)
        for k,(_,g),parts in zip(('57','58'),d[2:],zip(*repeats),strict=True):
            avg = np.mean(parts,0)
            out[k] = dict(total=evaluate(avg,g),luz=evaluate(avg[g[:,4]>0],g[g[:,4]>0]),
                           semillas=[evaluate(a,g) for a in parts])
        result[kind] = out
        save(ROOT/'sonda-parcial.json',result)
    save(HERE/'datos/Sonda.json',result)

if __name__=='__main__':
    main()
