"""Distribución del T90. El detector queda fuera de este reloj."""
from functools import lru_cache
import numpy as np
from scipy.ndimage import gaussian_filter1d
import torch
from torch import nn
from torch.nn import functional as F
from red30 import TIME,normalize,quantile
from senal30 import AXIS

KINDS=('testigo','pareado','escala')


def represent(x):
    if x.shape[1:]!=(104,124) or not np.isfinite(x).all():
        raise ValueError('Serie de color incompatible')
    # Bloques RGB logarítmicos de senal30. Se conserva la señal observada
    # aunque falange, cámara, reflejo y centro tengan ritmos parecidos.
    tip=x[:,:,15:18]
    annulus=x[:,:,18:21]
    prox=x[:,:,:3]
    dist=x[:,:,3:6]
    grid=x[:,:,49:52]
    extra=[]
    for patch in (tip,tip-prox,tip-dist,tip-annulus,grid-prox,annulus-prox):
        r,g,b=patch.transpose(2,0,1)
        extra.extend((g-r,b-r,g-.5*(r+b)))
    colors=np.stack(extra,axis=2)
    # Dos escalas temporales y una referencia terminal mantenida por separado.
    fine=gaussian_filter1d(colors,1.35,axis=1,mode='nearest')
    broad=gaussian_filter1d(colors,3.75,axis=1,mode='nearest')
    valid=x[:,:,-1:]
    tail=valid*(AXIS[None,:,None]>=10.5)
    end=(broad*tail).sum(1,keepdims=True)/np.maximum(1,tail.sum(1,keepdims=True))
    amplitude=np.maximum(.025,abs(fine[:,1:6].mean(1,keepdims=True)-end))
    relative=np.clip((broad-end)/amplitude,-3.,3.)
    diff=np.gradient(broad,axis=1)
    scale=np.broadcast_to(((AXIS-6.)/5.).astype('f')[None,:,None],valid.shape)
    return np.concatenate([x,fine,broad-end,relative,diff,scale],axis=2).astype('f',copy=False)


def encoded(x):
    return np.concatenate([represent(x[i:i+256]) for i in range(0,len(x),256)])


class Block(nn.Module):
    def __init__(self,n,dilation):
        super().__init__()
        self.f=nn.Sequential(nn.Conv1d(n,n,5,dilation=dilation,padding=dilation*2,padding_mode='replicate'),
                             nn.BatchNorm1d(n),nn.SiLU(),nn.Conv1d(n,n,1))

    def forward(self,x):
        return x+self.f(x)


class Clock(nn.Module):
    def __init__(self,n,kind):
        super().__init__()
        width=32
        rates=(1,2,4,8,8,2) if kind!='escala' else (1,3,5,9,4,1)
        self.encoder=nn.Sequential(nn.Conv1d(n,width,1),nn.BatchNorm1d(width),nn.SiLU(),
                                   *(Block(width,k) for k in rates),nn.BatchNorm1d(width),nn.SiLU())
        self.read=nn.Conv1d(width,3,1)

    def forward(self,z):
        return self.read(self.encoder(z.transpose(1,2))).transpose(1,2)


def distribution(raw):
    mass=raw[:,:,0].softmax(1)
    mean=mass@TIME
    surv=raw[:,:,1].sigmoid()
    area=TIME[0]*surv[:,0]+torch.trapezoid(surv,TIME,dim=1)
    return mass,mean,surv,area


@lru_cache(maxsize=4)
def load(path):
    obj=torch.load(path,map_location='cpu',weights_only=True)
    m=Clock(len(obj['mu']),obj['kind'])
    m.load_state_dict(obj['state'])
    return m.eval(),obj['mu'],obj['sd']


@torch.inference_mode()
def read_clock(path,x):
    m,mu,sd=load(path)
    results=[]
    for start in range(0,len(x),160):
        data=normalize(torch.from_numpy(x[start:start+160]),mu,sd)
        raw=m(data)
        mass,mean,surv,area=distribution(raw)
        median=quantile(mass,.50)
        # Centro de la región continua de más masa dentro del medio segundo.
        local=F.avg_pool1d(mass[:,None],7,stride=1,padding=3)[:,0]
        focus=TIME[torch.argmax(local,1)]
        radius=quantile(mass,.85)-quantile(mass,.15)
        results.append(torch.stack((mean,area,median,focus,radius),1).numpy())
    v=np.vstack(results).astype(float)
    if not np.isfinite(v).all():
        raise ValueError('Reloj no finito')
    return v
