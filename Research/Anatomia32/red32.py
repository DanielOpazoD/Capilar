"""Una red multiescala con salidas de anatomía visible y lugar del contacto."""
from functools import lru_cache
from pathlib import Path
import sys
import time

import numpy as np
import torch
from torch import nn
from torch.nn import functional as fn

from escena32 import H, W


def block(a,b):
    return nn.Sequential(nn.Conv2d(a,b,3,padding=1,bias=False),nn.BatchNorm2d(b),nn.SiLU(),
                         nn.Conv2d(b,b,3,padding=1,bias=False),nn.BatchNorm2d(b),nn.SiLU())


class ContactNet(nn.Module):
    def __init__(self):
        super().__init__()
        self.front = block(9,12)
        self.mid = block(12,24)
        self.deep = block(24,48)
        self.core = block(48,64)
        self.up1 = block(112,40)
        self.up2 = block(64,24)
        self.up3 = block(36,16)
        self.head = nn.Conv2d(16,12,1)

    def forward(self,x):
        x = x.permute(0,3,1,2).float()/64.-2.
        a = self.front(torch.cat((x,x[:,:3]-x[:,3:]),1))
        b = self.mid(fn.max_pool2d(a,2))
        c = self.deep(fn.max_pool2d(b,2))
        d = self.core(fn.max_pool2d(c,2))
        def join(q,s):
            return torch.cat((fn.interpolate(q,scale_factor=2,mode='nearest'),s),1)
        u = self.up1(join(d,c))
        v = self.up2(join(u,b))
        return self.head(self.up3(join(v,a)))


Y,X = np.indices((H,W),dtype='f')
GRID = np.stack([(X+.5)*90/W-.5,(Y+.5)*128/H-.5],axis=-1)


def heatmap(centers):
    dist = np.square(GRID[None]-centers[:,None,None,:]).sum(-1)
    g = np.exp(-dist/(2*3.1**2))
    return g/g.sum((1,2),keepdims=True)


def coordinates(logits):
    # Moda y centroide local. Nunca promediar dos máximos en dedos distintos.
    a = logits.reshape(len(logits),-1)
    peak = GRID.reshape(-1,2)[a.argmax(1)]
    near = (np.square(GRID[None]-peak[:,None,None]).sum(-1)<=8**2)
    p = np.exp(logits-logits.max((1,2),keepdims=True))
    p /= p.sum((1,2),keepdims=True)
    mass = (p*near).sum((1,2))
    center = ((p*near)[...,None]*GRID).sum((1,2))/mass[:,None]
    return center,mass


@lru_cache(2)
def load(path):
    model = ContactNet()
    model.load_state_dict(torch.load(path,weights_only=True,map_location='cpu'))
    return model.eval()


@torch.inference_mode()
def predict(net,x):
    dev = next(net.parameters()).device
    out = np.concatenate([net(torch.as_tensor(part,device=dev)).cpu().numpy()
                          for part in np.array_split(x,(len(x)+63)//64)])
    c,m = coordinates(out[:,11])
    masks = np.stack([out[:,:7].argmax(1),out[:,7:11].argmax(1)],axis=1).astype('uint8')
    return c,m,masks


def train(work,epochs=21):
    torch.manual_seed(3232)
    torch.set_num_threads(3)
    device = 'mps' if torch.backends.mps.is_available() else 'cpu'
    rng = np.random.default_rng(32)
    with np.load(work/'formar.npz') as data:
        x = torch.as_tensor(data['x'],device=device)
        y = torch.as_tensor(data['y'].astype('int64'),device=device)
        g = torch.as_tensor(heatmap(data['c']),device=device)
        seeds = set(data['seed'])
    with np.load(work/'desarrollo.npz') as dev:
        assert not seeds.intersection(dev['seed'])
        vx,vc = dev['x'],dev['c']
        assert np.array_equal(vx[::2,:,:,3:],vx[1::2,:,:,3:])
    net = ContactNet().to(device)
    print(device,sum(p.numel() for p in net.parameters()),flush=True)
    w = torch.tensor([.3,1.8,.7,.65,1.25,2.3,1.25],device=device)
    opt = torch.optim.AdamW(net.parameters(),lr=.002,weight_decay=.0002)
    schedule = torch.optim.lr_scheduler.CosineAnnealingLR(opt,epochs,eta_min=.00012)
    for epoch in range(epochs):
        t = time.time()
        net.train()
        for idx in np.array_split(rng.permutation(len(x)),len(x)//64):
            ids = torch.as_tensor(idx,device=device)
            inp = x[ids].float()
            # Fotometría distinta por toma, manteniendo intactas las coordenadas.
            gain = torch.rand((len(idx),1,1,6),device=device)*.18+.91
            pred = net((inp*gain+torch.randn_like(inp)*1.85).clamp(0,255))
            truth = y[ids]
            seg = fn.cross_entropy(pred[:,:7],truth[:,0],weight=w)
            pad = fn.cross_entropy(pred[:,7:11],truth[:,1],weight=w[:4])
            h = fn.log_softmax(pred[:,11].flatten(1),dim=1)
            loss = .8*seg+pad-.65*(h*g[ids].flatten(1)).sum(1).mean()
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
        schedule.step()
        c,m,_ = predict(net.eval(),vx)
        err = np.linalg.norm(c-vc,axis=1)
        print(epoch+1,round(time.time()-t,2),round(float(loss.detach()),3),
              np.percentile(err,[50,90,99]).round(2),'cerca',sum(err<=8),
              'dobles',sum((err<=8).reshape(-1,2).all(1)),round(float(m.mean()),3),flush=True)
        if (epoch+1)%5==0 or epoch+1==epochs:
            torch.save(net.state_dict(),work/'partes32.pt')


if __name__=='__main__':
    train(Path(sys.argv[1]))
