"""Estimador de cambio inspirado por Fable. Aprende diferencias de déficit en ventanas de una vista."""
from functools import lru_cache
from hashlib import sha256
import os
import time
import numpy as np
import torch
from torch import nn
from banco43 import ROOT,AXIS
from representacion40 import optics
from cromatico41 import color

PATH = ROOT/'pesos'/'cambio.pt'


class Change(nn.Module):
    def __init__(self):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(158,96),nn.SiLU(),nn.Linear(96,64),nn.SiLU(),nn.Linear(64,2))

    def forward(self,x):
        # Al invertir dos ventanas el incremento cambia de signo. Dos ventanas
        # idénticas siempre dan cero independientemente del tiempo que las separa.
        a,b = x.chunk(2,-1)
        ma,sa = self.net(x).unbind(-1)
        mb,sb = self.net(torch.cat((-a,b),-1)).unbind(-1)
        return .08*(ma-mb),.012+.04*torch.nn.functional.softplus(.5*(sa+sb))


def moments(z):
    # Recibir solo las 79 componentes ópticas por instante, sin calidad ni tiempo.
    w = np.lib.stride_tricks.sliding_window_view(z,5,axis=1)
    return w.mean(-1),w.std(-1)


def train():
    from entrenar43 import samples
    if PATH.exists() or (ROOT/'regla.json').exists():
        raise FileExistsError('Estimador de cambios ya fijado')
    torch.manual_seed(4381)
    rng = np.random.default_rng(4361)
    x,mask,d,empty = samples()
    z = x[:,:,:79].copy()
    del x
    mu,sd = moments(z)
    mask[:,:2] = 0.
    valid = np.lib.stride_tricks.sliding_window_view(mask,5,axis=1).min(-1)>.5
    debt = np.lib.stride_tricks.sliding_window_view(d,5,axis=1).mean(-1)
    debt[empty>.5] = 0.
    # Crear pares de ventanas de 1 a 30 segundos de separación sin proporcionar
    # el desfase a la red. Las mesetas y controles tienen objetivo cero.
    rows = []
    for i in range(len(z)):
        ind = np.flatnonzero(valid[i])
        if len(ind)<8:
            continue
        a,b = rng.choice(ind,size=(2,96))
        ok = (abs(a-b)>=5)&(abs(a-b)<=150)
        a,b = a[ok],b[ok]
        v = np.column_stack((mu[i,a]-mu[i,b],sd[i,a]+sd[i,b],debt[i,a]-debt[i,b]))
        rows.append(v)
    data = np.concatenate(rows).astype('f')
    scale = np.maximum(.001,np.sqrt((data[:,:-1]**2).mean(0)))
    device = os.getenv('DEVICE','mps' if torch.backends.mps.is_available() else 'cpu')
    features = torch.tensor(np.clip(data[:,:-1]/scale,-7.,7.),device=device)
    target = torch.tensor(data[:,-1],device=device)
    net = Change().to(device)
    epochs = 32
    opt = torch.optim.AdamW(net.parameters(),lr=.003,weight_decay=.02)
    schedule = torch.optim.lr_scheduler.CosineAnnealingLR(opt,epochs,eta_min=.0001)
    start = time.monotonic()
    for epoch in range(epochs):
        for j in torch.tensor(rng.permutation(len(data)),device=device).split(4096):
            m,s = net(features[j])
            y = target[j]
            error = (y-m)/s
            loss = (1.5*torch.log1p(.5*error.square())+s.log()+1.5*abs(y-m)).mean()
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
        schedule.step()
        if (epoch+1)%8==0:
            print(epoch+1,round(float(loss.detach()),3),len(data),round(time.monotonic()-start,2),flush=True)
    assert torch.isfinite(loss)
    torch.save(dict(state=net.cpu().state_dict(),scale=torch.tensor(scale),n=len(data)),PATH.with_suffix('.part'))
    PATH.with_suffix('.part').replace(PATH)


@lru_cache(1)
def model():
    p = torch.load(PATH,map_location='cpu',weights_only=True)
    net = Change()
    net.load_state_dict(p['state'])
    return net.eval(),p['scale'].numpy()


def digest():
    return sha256(PATH.read_bytes()).hexdigest()


@torch.inference_mode()
def increments(grids):
    if not len(grids):
        return []
    net,scale = model()
    mask = grids[:,:,-1].copy()
    mask[:,:2] = 0.
    valid = np.lib.stride_tricks.sliding_window_view(mask,5,axis=1).min(-1)>.5
    mu,sd = moments(np.delete(optics(grids),9,axis=2))
    ref = np.log(grids[:,:,150:204].reshape(len(grids),len(AXIS),18,3).clip(.025,.99))
    chroma = color(grids)-np.median(ref[:,:,:,1]-ref[:,:,:,0],axis=2)
    raw = np.lib.stride_tricks.sliding_window_view(chroma,5,axis=1).mean(-1)
    out = []
    for i,row in enumerate(valid):
        idx = np.flatnonzero(row)
        if len(idx)<6:
            out.append(None)
            continue
        b = idx[-1]
        data = np.column_stack((mu[i,idx]-mu[i,b],sd[i,idx]+sd[i,b]))
        m,s = net(torch.from_numpy((data/scale).clip(-7.,7.)))
        out.append(np.column_stack((AXIS[idx+2],m.numpy(),s.numpy(),raw[i,idx]-raw[i,b])))
    return out


if __name__=='__main__':
    torch.set_num_threads(2)
    train()
