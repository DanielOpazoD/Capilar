"""Segunda hipótesis espacial obtenida exclusivamente durante la presión."""
from pathlib import Path
import sys

import numpy as np
import torch
from torch.nn import functional as F

from red32 import ContactNet,load,heatmap,coordinates
from escena32 import reduced


def train(work):
    with np.load(work/'formar.npz') as f:
        assert set(f['seed'])==set(range(320001,321201))
        rgb = f['x'][::2,:,:,:3]
        label = f['y'][::2,0]
        c = f['c'][::2]
    rng = np.random.default_rng(3239)
    torch.manual_seed(3239)
    dev = 'mps' if torch.backends.mps.is_available() else 'cpu'
    net = ContactNet().to(dev)
    opt = torch.optim.AdamW(net.parameters(),lr=.002,weight_decay=.0002)
    schedule = torch.optim.lr_scheduler.CosineAnnealingLR(opt,18,eta_min=.00012)
    g = heatmap(c)
    # Nunca usar la segunda toma de la pareja.
    for epoch in range(18):
        net.train()
        for ids in np.array_split(rng.permutation(len(c)),40):
            a,b,h = rgb[ids],label[ids],g[ids]
            turn = rng.random(len(ids))<.5
            for v in (a,b,h):
                v[turn] = v[turn,:,::-1]
            im = torch.as_tensor(a,device=dev).float()
            im = im*(.85+.3*torch.rand((len(ids),1,1,3),device=dev))+torch.randn_like(im)*2.
            out = net(torch.cat([im,im],dim=-1))
            seg = F.cross_entropy(out[:,:7],torch.as_tensor(b,device=dev,dtype=torch.long))
            heat = F.log_softmax(out[:,11].flatten(1),dim=1)
            loss = seg-(heat*torch.as_tensor(h,device=dev).flatten(1)).sum(1).mean()
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
        schedule.step()
        print(epoch+1,round(float(loss.detach()),4),flush=True)
    torch.save(net.cpu().state_dict(),work/'testigo32.pt')


@torch.inference_mode()
def witness(before,net):
    im = reduced(before[:,:,::-1])
    pair = np.concatenate([im,im],axis=2)
    x = np.stack([pair,pair[:,::-1]])
    heat = net(torch.from_numpy(x))[:,11].numpy()
    c,m = coordinates(((heat[0]+heat[1,:,::-1])/2)[None])
    return c[0],float(m[0])


def check(r,frames,net):
    if 'estimate32' not in r:
        return None
    t,im,_,_ = frames
    j = np.argmin(abs(t-r['start']+.38))
    center,mass = witness(im[j],net)
    q = r['new']
    k = np.searchsorted(q['time'],r['start']+.50)
    if k>=len(q['time']):
        return None
    distance = float(np.linalg.norm(center-q['center'][k]))
    return dict(distance=distance,mass=mass,center=center.tolist(),ok=bool(distance<=12. and mass>=.55))


if __name__=='__main__':
    torch.set_num_threads(2)
    train(Path(sys.argv[1]))
