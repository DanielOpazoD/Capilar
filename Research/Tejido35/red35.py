"""Estimación temporal de déficit, probabilidad de cruce y supervivencia del cambio de color."""
from functools import lru_cache
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
from campos35 import AXIS,ROOT
from red33 import Layer

SEEDS=(35023,35051,35089)
BRANCHES={'color':'color','tejido':'tejido','ritmo':'tejido'}


class Clock(nn.Module):
    def __init__(self,dim):
        super().__init__()
        w=48
        self.local=nn.Sequential(nn.Conv1d(dim,w,1),nn.BatchNorm1d(w),nn.SiLU(),
                                 Layer(w,1),Layer(w,2),Layer(w,3),nn.BatchNorm1d(w),nn.SiLU())
        self.joint=nn.Sequential(nn.Conv1d(4*w,w,1),nn.BatchNorm1d(w),nn.SiLU(),
                                 Layer(w,1),Layer(w,4),Layer(w,8),Layer(w,2),Layer(w,1),
                                 nn.BatchNorm1d(w),nn.SiLU())
        self.curve=nn.Conv1d(w,3,1)
        self.detect=nn.Sequential(nn.Linear(4*w,w),nn.SiLU(),nn.Linear(w,1))
        self.register_buffer('axis',torch.tensor(AXIS))

    def forward(self,z,visible):
        local=self.local(z.transpose(1,2))
        def pool(a,mask):
            m=mask[:,None]
            return (a*m).sum(2,keepdim=True)/m.sum(2,keepdim=True).clamp_min(1.)
        # El final usa tiempo válido, sin repetir la última muestra durante un hueco.
        last=(visible*self.axis).amax(1,keepdim=True)
        cover=[visible*(self.axis<=1.65),visible*((self.axis>1.65)&(self.axis<=5.65)),
               visible*(self.axis>=last-2.50)]
        common=[pool(local,m).expand_as(local) for m in cover]
        context=local+self.joint(torch.cat([local,*common],1))
        proof=self.detect(torch.cat([pool(context,m) for m in [*cover,visible]],1).squeeze(-1))
        # Excluir como candidatos a cruce los instantes posteriores a la última observación.
        raw=self.curve(context).transpose(1,2)
        eligible=self.axis<=last
        where=raw[:,:,0]-(~eligible).float()*50.
        pdf=where.softmax(1)
        peak=(pdf*self.axis).sum(1)
        survival=raw[:,:,1].sigmoid()
        curve=F.logsigmoid(raw[:,:,2]).clamp_min(-6.)
        def area(y):
            return .15+.20*(y*eligible).sum(1)
        integral=area(survival)
        # Integrar la probabilidad suave de que falte más del 10 %.
        threshold=area(((curve+2.302585)*6.).sigmoid())
        value=.24*peak+.42*integral+.34*threshold
        return value,proof.flatten(),where,raw[:,:,1],curve,peak,integral,threshold


def scale(z,mean,std,visible):
    return ((z-mean)/std).clamp(-6.,6.)*visible[:,:,None]


@lru_cache(12)
def params(branch,seed):
    obj=torch.load(ROOT/'pesos'/f'{branch}-{seed}.pt',map_location='cpu',weights_only=True)
    if obj['branch']!=branch or obj['seed']!=seed:
        raise ValueError('Pesos incompatibles')
    net=Clock(len(obj['mean']))
    net.load_state_dict(obj['net'])
    return net.eval(),obj['mean'],obj['std']


@torch.inference_mode()
def infer(z,mask,branch,curves=False):
    if branch not in BRANCHES:
        raise ValueError('Reloj desconocido')
    all_rows=[]
    traces=[]
    for i in range(0,len(z),128):
        x=torch.as_tensor(z[i:i+128],dtype=torch.float32)
        visible=torch.as_tensor(mask[i:i+128],dtype=torch.float32)
        values=[]
        series=[]
        for seed in SEEDS:
            net,mean,std=params(branch,seed)
            t,p,_,_,logd,peak,integral,cross=net(scale(x,mean,std,visible),visible)
            values.append(torch.stack([t,p,peak,integral,cross],1).numpy())
            if curves:
                series.append(logd.exp().numpy())
        all_rows.append(np.stack(values,1))
        if curves:
            traces.append(np.mean(series,0))
    a=np.concatenate(all_rows)
    if not np.isfinite(a).all():
        raise ValueError('Predicción no finita')
    return (a,np.concatenate(traces)) if curves else a
