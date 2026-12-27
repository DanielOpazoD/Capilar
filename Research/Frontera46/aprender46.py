"""Ensambles pequeños, mano como unidad de partición, sin ajustar con 46."""
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from neurona46 import FILE,apply,estimate
from banco46 import ROOT,save
from preparar46 import examples
from entrenar46 import trainable

def data():
    with np.load(ROOT/'formas.npz',allow_pickle=False) as f:
        x,y,k,t,g = (f[q] for q in 'xyktg')
    age,dt,debt,pause,valid,passed,normal,train = y.T
    use = train.astype(bool)
    mu = np.mean(x[use],axis=0)
    sd = np.std(x[use],axis=0).clip(.0001)
    return x,y,k,t,g,mu,sd

def fit(j):
    torch.set_num_threads(1)
    torch.manual_seed(46317+j)
    rng = np.random.default_rng(460008+j)
    x,y,k,t,g,mu,sd = data()
    age,dt,debt,pause,valid,passed,normal,train = y.T
    kept = np.unique(g[train>0])
    chosen = rng.choice(kept,size=int(.90*len(kept)),replace=False)
    ix = np.flatnonzero(np.isin(g,chosen))
    assert train[ix].all()
    target = np.column_stack([np.log(np.maximum(.23,1.-dt/age)).clip(-1.38,1.3)/.31,
         ((debt-.1)/.04).clip(-2.,3.5),passed,pause,valid,normal])
    z = torch.tensor(((x-mu)/sd).clip(-4.,4.),dtype=torch.float32)
    label = torch.tensor(target,dtype=torch.float32)
    net = nn.Sequential(nn.Linear(z.shape[1],80),nn.SiLU(),nn.Dropout(.11),
                        nn.Linear(80,40),nn.SiLU(),nn.Dropout(.08),nn.Linear(40,5))
    opt = torch.optim.AdamW(net.parameters(),lr=.0024,weight_decay=.01)
    for epoch in range(32):
        if epoch in (19,28):
            opt.param_groups[0]['lr'] *= .35
        for part in np.array_split(rng.permutation(ix),1+len(ix)//512):
            truth,d,yes,resume,ok,continuous = label[part].T
            b = z[part]
            out = net(b+.016*torch.randn_like(b))
            guess,logscale,level,a,p = out.T
            scale = logscale.clip(-2.3,1.5)
            residual = torch.sqrt((guess-truth).square()+.002)
            loss = ((.50*residual+residual*torch.exp(-scale)+scale)*ok*(1.+.35*continuous)
                    +.40*F.smooth_l1_loss(level,d,reduction='none')
                    +.28*F.binary_cross_entropy_with_logits(a,yes,reduction='none')
                    +.18*F.binary_cross_entropy_with_logits(p,resume,reduction='none')).mean()
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(),3.)
            opt.step()
    net.eval()
    w = {n+str(i):a.detach().numpy() for i,q in enumerate(net[::3])
         for n,a in [('w',q.weight),('b',q.bias)]}
    return w,net(z[:32]).detach().numpy()

if __name__=='__main__':
    with ProcessPoolExecutor(6) as pool:
        pairs = list(pool.map(fit,range(12)))
    x,y,k,t,g,mu,sd = data()
    w = {n:np.stack([a[n] for a,b in pairs]) for n in pairs[0][0]}
    nonempty = {r['seed']:r['duration'] for r,b in examples() if trainable(dict(r,bank=b))}
    w.update(mu=mu,sd=sd,median=np.median(list(nonempty.values())))
    assert np.allclose(apply(x[:32],w),np.stack([b for a,b in pairs]),atol=2.e-5)
    np.savez_compressed(FILE,**w)
    print(sha256(FILE.read_bytes()).hexdigest())
    sel = y[:,-1]==0
    pred = estimate(x[sel],w)
    result = {}
    for key,at,z in zip(k[sel],t[sel],pred,strict=True):
        result.setdefault(str(key),{})[str(at)] = z.tolist()
    save(ROOT/'dev_red.json',result)
    for days in (-5,-3,-1,1,3,5,10):
        ix = (np.abs(days-y[sel,1])<.5)&(y[sel,4]>0)
        print(days,ix.sum(),np.round(np.mean(abs(y[sel,1][ix]-pred[ix,0])),2),
                 np.round(np.median(pred[ix],axis=0),3))
