"""Separador óptico temporal. Inferencia a partir de los píxeles BGR, sin la verdad del simulador."""
import torch
from torch import nn
from torch.nn import functional as F
from mundo62 import blocks

class TCN(nn.Module):
    def __init__(self,width,d):
        super().__init__()
        self.branch=nn.Sequential(nn.Conv1d(width,width,5,dilation=d,padding=2*d,bias=False),
             nn.BatchNorm1d(width),nn.SiLU(),nn.Dropout(.09),nn.Conv1d(width,width,1))
    def forward(self,x):
        return x+self.branch(x)

def block(i,o,stride):
    return nn.Sequential(nn.Conv2d(i,o,3,stride=stride,padding=1,bias=False),nn.BatchNorm2d(o),nn.SiLU())

def center(v):
    return v-v.mean(1,keepdim=True)

def encode(x):
    a=(x.float()+8.).log()
    u=center(a)
    ref=u[:,:,17:23,2:10].mean((2,3),True)
    d=u-ref
    return torch.cat((u*13.,d*15.,(a-4.9)*1.45,(u[...,1:2]-u[...,2:])*18.,
                     (d[...,1:2]-d[...,2:])*18.,(a[...,2:]-a[...,:1])),dim=-1).clamp(-5.,5.)

def differential(rgb):
    f=(rgb.clamp(1.,255.)+8.).log()
    c=f[...,1]-f[...,2]
    return (c[:,:,:4]-c[:,:,4:].mean((2,3),True))*11.

class Separator(nn.Module):
    def __init__(self,mode):
        super().__init__()
        assert mode in (0,1,2)
        self.mode=mode
        self.spatial=nn.Sequential(block(12,32,2),block(32,64,2),block(64,64,1))
        self.gate=nn.Conv2d(64,1,1)
        self.context=nn.Sequential(nn.Conv1d(128,96,1),nn.BatchNorm1d(96),nn.SiLU(),TCN(96,1),TCN(96,3))
        self.modulate=nn.Linear(96,64)
        self.decoder=nn.Sequential(nn.Conv2d(64,48,1),nn.SiLU(),nn.Conv2d(48,12,1))
        self.axes=nn.Linear(96,3)
        self.mix=nn.Sequential(nn.Conv1d(96+12*3+4,112,1),nn.BatchNorm1d(112),nn.SiLU(),
                                   *[TCN(112,d) for d in (1,2,4,8,12)])
        self.curve=nn.Sequential(nn.LayerNorm(112),nn.Linear(112,40),nn.SiLU(),nn.Linear(40,2))
        self.global_head=nn.Sequential(nn.LayerNorm(448),nn.Linear(448,192),nn.SiLU(),
                                    nn.Dropout(.16),nn.Linear(192,101))
    def forward(self,x,ablate=''):
        b=len(x)
        z=self.spatial(encode(x).flatten(0,1).permute(0,3,1,2))
        w=self.gate(z).flatten(2).softmax(-1)
        p=z.flatten(2)
        summary=torch.cat(((w*p).sum(-1),p.mean(-1)),1).reshape(b,64,128)
        h=self.context(summary.transpose(1,2)).transpose(1,2)
        angles=self.axes(h).float()
        field=z+self.modulate(h).reshape(b*64,64,1,1)
        maps=self.decoder(field).permute(0,2,3,1).reshape(b,64,6,3,4,3).transpose(2,4).transpose(3,4).float()
        # [video, tiempo, componente, fila, columna, BGR]. Especular y blanqueo positivos.
        blood=F.softplus(maps[:,:,0]-2.)*11.
        spec=F.softplus(maps[:,:,1]-2.5)*11.
        motion=maps[:,:,2]*6.
        common=maps[:,:,3].mean((2,3),keepdim=True).expand_as(spec)*3.
        parts=torch.stack((blood,spec,motion,common),2)
        avg=blocks(x.float())
        glow=spec if self.mode and ablate!='brillo' else 0.*spec
        geo=motion if self.mode==2 and ablate!='movimiento' else 0.*motion
        clean=avg-glow-center(geo+common) if self.mode else avg
        c=center(differential(clean)).flatten(2)
        dc=torch.diff(c,dim=1,prepend=c[:,:1])
        ddc=torch.diff(dc,dim=1,prepend=dc[:,:1])
        local=torch.cat((c,dc,ddc),2).clamp(-4.,4.)
        features=torch.cat((h,local,angles if self.mode==2 and ablate!='movimiento' else angles*0.,
                         glow.mean((2,3,4))[:,:,None]/8.),2)
        t=self.mix(features.transpose(1,2)).transpose(1,2)
        curve=self.curve(t).float()
        bins=F.interpolate(curve[:,:,:1].transpose(1,2),size=100,mode='linear',align_corners=False)[:,0]
        global_scores=self.global_head(t.reshape(b,4,16,-1).mean(2).flatten(1)).float()
        return global_scores[:,:100]+bins,global_scores[:,100],curve[:,:,1].sigmoid(),angles,parts

def loss(net,x,y,deficit,pose,parts=None,paired=False):
    s,logits,d,a,maps=net(x)
    centers=(torch.arange(100,device=x.device)+.5)*.1
    expected=(-.5*((centers[None]-y[:,None])/.16)**2).softmax(1)
    p=s.softmax(1)
    yes=(y>0).float()
    nll=-(expected*s.log_softmax(1)).sum(1)
    crps=(p.cumsum(1)-expected.cumsum(1)).square().mean(1)
    early=(p*(centers[None]<y[:,None]-.50)).sum(1)
    fail=F.binary_cross_entropy_with_logits(logits,yes,reduction='none')
    value=((nll+2.5*crps+.27*early)*yes+1.65*fail*(1.45-.45*yes)).mean()
    if paired:
        good,bad=logits.chunk(2)
        value=value+.35*F.softplus(.6-good+bad).mean()
    # Una etiqueta ausente se excluye solo de su pérdida auxiliar.
    present=deficit>=0
    delta=(d-deficit).abs()
    value=value+2.5*(delta*present*(1.+2.*(deficit<.2))).mean()
    if net.mode:
        if parts is not None:
            k=4 if net.mode==2 else 2
            value=value+.32*F.smooth_l1_loss(maps[:,:,:k],parts[:,:,:k])
        if net.mode==2:
            geo=pose*pose.new_tensor([8.,10.,2.])
            aux=((a-geo).abs()*(pose[:,:,:1]>-5.)).mean()
            residual=center(blocks(x.float())-maps.sum(2))
            value=value+.14*aux+.15*F.smooth_l1_loss(residual,torch.zeros_like(residual))
    return value
