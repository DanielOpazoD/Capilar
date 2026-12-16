"""Dos salidas observables. Presencia de señal y distribución del instante de cruce."""
from functools import lru_cache
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
from senal30 import AXIS

TIME=torch.tensor(AXIS,dtype=torch.float32)
KINDS={'directa':3011,'tardia':3012,'local':3013,'ritmo':3014}


class Layer(nn.Module):
    def __init__(self,w,d):
        super().__init__()
        self.block=nn.Sequential(nn.Conv1d(w,w,5,padding=2*d,dilation=d,padding_mode='replicate'),
                                 nn.BatchNorm1d(w),nn.SiLU(),nn.Dropout1d(.08),nn.Conv1d(w,w,1))

    def forward(self,x):
        return x+self.block(x)


class Model(nn.Module):
    def __init__(self,n,kind):
        super().__init__()
        width=32
        rates=(1,2,3,2) if kind=='local' else (1,2,4,8,3)
        self.encoder=nn.Sequential(nn.Conv1d(n,width,1),nn.BatchNorm1d(width),nn.SiLU(),
                                   *[Layer(width,d) for d in rates],nn.BatchNorm1d(width),nn.SiLU())
        self.gate=nn.Sequential(nn.Linear(width*3,32),nn.SiLU(),nn.Dropout(.08),nn.Linear(32,1))
        self.out=nn.Conv1d(width,3,1)

    def forward(self,x):
        v=self.encoder(x.transpose(1,2))
        summary=torch.cat([v[:,:,:7].mean(-1),v[:,:,7:32].mean(-1),v.mean(-1)],1)
        return self.out(v).transpose(1,2),self.gate(summary).flatten()


def normalize(x,mu,std):
    return ((x-mu)/std).clamp(-6.,6.)


def outputs(raw):
    pdf=raw[:,:,0].softmax(1)
    mean=pdf@TIME
    survival=raw[:,:,1].sigmoid()
    area=TIME[0]*survival[:,0]+torch.trapezoid(survival,TIME,dim=1)
    return pdf,mean,survival,area


def quantile(pdf,v):
    c=pdf.cumsum(1)
    i=(c<v).sum(1).clamp_max(len(TIME)-1)
    j=torch.arange(len(i))
    return TIME[i]+.125*(.5-((c[j,i]-v)/pdf[j,i].clamp_min(1.e-8)).clamp(0,1))


@lru_cache(maxsize=6)
def load(path):
    p=torch.load(path,map_location='cpu',weights_only=True)
    model=Model(len(p['mu']),p['kind'])
    model.load_state_dict(p['net'])
    return model.eval(),p['mu'],p['std']


@torch.inference_mode()
def predict(path,x):
    model,mu,std=load(path)
    results=[]
    for start in range(0,len(x),192):
        raw,gate=model(normalize(torch.from_numpy(x[start:start+192]),mu,std))
        pdf,mean,surv,area=outputs(raw)
        med=quantile(pdf,.5)
        width=quantile(pdf,.85)-quantile(pdf,.15)
        mode=TIME[torch.argmax(F.avg_pool1d(pdf[:,None],7,stride=1,padding=3)[:,0],1)]
        values=torch.stack((mean,area,med,mode,width,gate),1)
        results.append(values.numpy().astype(float))
    return np.concatenate(results,axis=0)
