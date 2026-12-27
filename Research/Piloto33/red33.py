"""Contrastes del piloto E0. Misma cantidad de parámetros y misma pérdida por brazo."""
from functools import lru_cache
from pathlib import Path
import sys

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

from series33 import N,ROOT,CHANNELS,view

# entrada, referencia terminal, contexto global
ARMS={'control':('u',True,False),'libre':('u',False,False),'global':('u',True,True),
      'h1':('u',False,True),'flotante':('f',True,False),'h2':('a',True,False),
      'conjunto':('a',False,True)}
SEEDS=(33071,33079,33091)


class Layer(nn.Module):
    def __init__(self,width,d):
        super().__init__()
        self.net=nn.Sequential(nn.Conv1d(width,width,5,padding=2*d,dilation=d),
                               nn.BatchNorm1d(width),nn.SiLU(),nn.Conv1d(width,width,1))

    def forward(self,x):
        return x+self.net(x)


class Timer(nn.Module):
    def __init__(self,global_context):
        super().__init__()
        self.global_context=global_context
        w=32
        self.encoder=nn.Sequential(nn.Conv1d(96,w,1),nn.BatchNorm1d(w),nn.SiLU(),
                                   Layer(w,1),Layer(w,2),Layer(w,4),nn.BatchNorm1d(w),nn.SiLU())
        self.fuse=nn.Sequential(nn.Conv1d(4*w,w,1),nn.BatchNorm1d(w),nn.SiLU(),
                                Layer(w,5),Layer(w,3),Layer(w,1),nn.BatchNorm1d(w),nn.SiLU())
        self.head=nn.Conv1d(w,3,1)
        self.detector=nn.Sequential(nn.Linear(w*3,w),nn.SiLU(),nn.Linear(w,1))

    def forward(self,x,valid):
        a=self.encoder(x.transpose(1,2))
        if self.global_context:
            # Tres promedios enmascarados. Cada instante puede comparar la
            # respuesta local con inicio, cuerpo y cola sin ver otra muestra.
            def pool(lo,hi):
                mask=valid[:,None,lo:hi]
                y=(a[:,:,lo:hi]*mask).sum(2,keepdim=True)/mask.sum(2,keepdim=True).clamp_min(1.)
                return y.expand_as(a)
            contexts=[pool(0,8),pool(8,-20),pool(-20,None)]
        else:
            # Mismo presupuesto de parámetros. Ventanas locales de ±0,5 s.
            v=F.pad(a,(4,4),mode='replicate')
            contexts=[v[:,:,:-8],a,v[:,:,8:]]
        z=a+self.fuse(torch.cat([a,*contexts],dim=1))
        q=self.head(z).transpose(1,2)
        gate=self.detector(torch.cat([z[:,:,:8].mean(2),z[:,:,8:32].mean(2),z.mean(2)],1))
        return q,gate.flatten()


def distribution(raw,axis):
    mass=raw[:,:,0].softmax(1)
    avg=(mass*axis).sum(1)
    survival=raw[:,:,1].sigmoid()
    integral=axis[:,0]*survival[:,0]+((survival[:,1:]+survival[:,:-1])*.5*
                                      (axis[:,1:]-axis[:,:-1])).sum(1)
    return .70*avg+.30*integral,mass,avg,integral


def cost(raw,gate,axis,target,curves):
    t,_,_,_=distribution(raw,axis)
    dt=axis-target[:,None]
    present=(target>0.).float()
    pdf=torch.softmax(-.5*(dt/.23).square(),1)
    hit=F.smooth_l1_loss(t,target,beta=.32,reduction='none')
    where=-(pdf*F.log_softmax(raw[:,:,0],1)).sum(1)
    not_yet=F.binary_cross_entropy_with_logits(raw[:,:,1],(-dt/.19).sigmoid(),reduction='none').mean(1)
    logd=torch.log(curves.clamp_min(.0068))
    signal=F.smooth_l1_loss(F.logsigmoid(raw[:,:,2]).clamp_min(-5.),logd,beta=.34,reduction='none')
    signal=(signal*(.45+1.8*torch.exp(-.5*((logd+2.303)/.6).square()))).mean(1)
    reg=(hit+.30*where+1.8*not_yet+.55*signal)*present
    classification=F.binary_cross_entropy_with_logits(gate,present)
    return reg.sum()/present.sum().clamp_min(1.)+.55*classification


@lru_cache(32)
def model(path):
    obj=torch.load(path,weights_only=True,map_location='cpu')
    net=Timer(obj['context'])
    net.load_state_dict(obj['weights'])
    return net.eval(),obj['mean'],obj['std']


def prepare(raw,arm):
    source,anchor,_=ARMS[arm]
    return view(raw[:,CHANNELS.index(source)],anchor)


@torch.inference_mode()
def ensemble(work,arm,raw,seeds=SEEDS):
    estimates=[]
    for seed in seeds:
        net,mu,sd=model(work/f'{arm}-{seed}.pt')
        parts=[]
        for block in np.array_split(raw,(len(raw)+127)//128):
            x=torch.from_numpy(prepare(block,arm))
            output,score=net(((x-mu)/sd).clamp(-6.,6.),x[:,:,-2])
            t,mass,avg,area=distribution(output,x[:,:,-1])
            width=(mass*(x[:,:,-1]-avg[:,None]).square()).sum(1).sqrt()
            parts.append(torch.stack([t,score,width,(avg-area).abs()],1).numpy())
        estimates.append(np.concatenate(parts))
    pred=np.stack(estimates)
    return np.column_stack([pred.mean(0),pred[:,:,0].std(0)]).astype(float)
