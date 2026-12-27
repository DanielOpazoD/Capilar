"""Reconstrucción monocular de trayectorias en una cuadrícula material y distribución del T90."""
import torch
from torch import nn
from torch.nn import functional as F

def conv(i,o,s=1):
    return nn.Sequential(nn.Conv2d(i,o,3,stride=s,padding=1,bias=False),nn.BatchNorm2d(o),nn.SiLU())

class Temporal(nn.Module):
    def __init__(self,c,d):
        super().__init__()
        self.mix=nn.Sequential(nn.Conv1d(c,c,5,padding=2*d,dilation=d,bias=False),nn.BatchNorm1d(c),
                               nn.SiLU(),nn.Dropout(.08),nn.Conv1d(c,c,1))
    def forward(self,x):return x+self.mix(x)

def temporal(i,w,steps):
    return nn.Sequential(nn.Conv1d(i,w,1,bias=False),nn.BatchNorm1d(w),nn.SiLU(),
                         *(Temporal(w,d) for d in steps))

def relative(v):return v-v.mean(1,True)

class Tracker(nn.Module):
    def __init__(self,mode=0):
        super().__init__()
        self.mode=mode
        self.spatial=nn.Sequential(conv(8,32,2),conv(32,48,2),conv(48,48))
        self.pair=nn.Sequential(conv(96,48),conv(48,48))
        self.context=temporal(96,80,[1,3,5])
        self.pose=nn.Linear(80,3)
        self.project=nn.Linear(80,48)
        self.field=nn.Sequential(conv(48,32),nn.Conv2d(32,4,1))
        self.pool=nn.Sequential(nn.Conv2d(48,32,1),nn.SiLU())
        self.quality=nn.Conv2d(32,1,1)
        self.fusion=temporal(80+3*(32+8)+4,128,[1,2,4,8,13])
        self.curve=nn.Sequential(nn.LayerNorm(128),nn.Linear(128,48),nn.SiLU(),nn.Linear(48,1))
        self.head=nn.Sequential(nn.LayerNorm(512),nn.Linear(512,240),nn.SiLU(),nn.Dropout(.22),nn.Linear(240,101))
        y,x=torch.meshgrid(torch.arange(-14.,15.,4.),torch.arange(-10.,11.,4.),indexing='ij')
        self.register_buffer('centres',torch.stack((x,y),-1))
        self.register_buffer('scale',torch.tensor([12.,16.]))
        zones=torch.stack([torch.exp(-.5*(((x-d)/4.)**2+((y+6.)/5.)**2))*(y<4) for d in (-3.,3.)]+
                          [((y>=6)&(x.abs()<=6)).float()])
        self.register_buffer('regions',zones.flatten(1))
    def forward(self,z,static=False,unmasked=False):
        b,t=z.shape[:2]
        a=(z.float()+8.).log()
        d=relative(a)
        ref=d[:,:,22:29,5:19].mean((2,3),True)
        contrast=d[...,1:2]-d[...,2:3]
        inp=torch.cat(((a-4.8)*1.5,(d-ref)*14.,contrast*20.,d.mean(-1,True)*10.),-1)
        features=self.spatial(inp.flatten(0,1).permute(0,3,1,2).clamp(-5.,5.))
        ft=features.reshape(b,t,48,8,6)
        key=ft[:,2:6].mean(1,True)
        pairs=self.pair(torch.cat((ft,ft-key),2).flatten(0,1))
        ctx=torch.cat([features.mean((2,3)),pairs.mean((2,3))],1).reshape(b,t,96)
        h=self.context(ctx.transpose(1,2)).transpose(1,2)
        pose=self.pose(h).float()
        logits=self.field(pairs+self.project(h).reshape(b*t,48,1,1)).permute(0,2,3,1).float()
        flow=4.*torch.tanh(logits[...,:2]*.32)
        valid=logits[...,2]
        spec=F.softplus(logits[...,3]-2.)*.115
        grid=(self.centres+(flow*0 if static else flow))/self.scale
        # Remuestreo en la posición estimada del mismo material. La escala del flujo es el recorte 32x24.
        def align(x):
            return F.grid_sample(x.float(),grid,align_corners=False,padding_mode='border')
        f=align(self.pool(features))
        rgb=align(F.avg_pool2d(z.float().flatten(0,1).permute(0,3,1,2),2)).permute(0,2,3,1)
        ln=(rgb+8.).log().reshape(b,t,8,6,3)
        lin=(rgb/255.).clamp(.001,1.).pow(2.2).reshape_as(ln)
        # Proyecciones ortogonales a (1,1,1) en intensidad lineal para el brillo casi blanco.
        rg=lin[...,2]-lin[...,1]
        rb=lin[...,2]-lin[...,0]
        inv=torch.stack((rg,rb,rg/(rb.abs()+.055)),dim=-1)
        chroma=ln[...,2:3]-ln[...,1:2]
        extra=torch.cat((relative(ln)*12.,relative(inv)*14.,relative(chroma)*25.,chroma*3.),-1)
        values=torch.cat((f.flatten(2),extra.reshape(b*t,48,8).transpose(1,2).clamp(-5.,5.)),1)
        q=self.quality(f.to(features.dtype)).float().clamp(-3.,3.).exp().flatten(2)
        reliability=valid.sigmoid()*torch.exp(-spec/(.065,.12,.085)[self.mode])
        reliability=reliability*(1.-.95*torch.sigmoid((rgb.amax(-1)-248.)*.8))
        support=self.regions[None]*q*(1. if unmasked else .012+reliability.flatten(1)[:,None])
        weight=support/support.sum(-1,True).clamp_min(.001)
        summary=(weight@values.transpose(1,2)).reshape(b,t,120)
        m=torch.stack([valid.sigmoid(),spec*10.,flow[...,0],flow[...,1]],-1).mean((1,2)).reshape(b,t,4)
        r=self.fusion(torch.cat((summary,m,h),-1).transpose(1,2))
        curve=self.curve(r.transpose(1,2)).squeeze(-1).float().sigmoid()
        pred=self.head(F.adaptive_avg_pool1d(r,4).flatten(1)).float()
        return dict(time=pred[:,:100],event=pred[:,100],curve=curve,pose=pose,
          flow=flow.reshape(b,t,8,6,2),valid=valid.reshape(b,t,8,6),spec=spec.reshape(b,t,8,6))

def criterion(o,y,aux,offset,valid,highlight,mode,paired):
    truth=(y>0).float()
    centers=torch.arange(100,device=y.device)*.1+.05
    err=centers-y[:,None]
    target=(-(err/(.16,.21,.25)[mode]).square()*.5).softmax(-1)
    logp=o['time'].log_softmax(-1)
    timing=(-(target*logp).sum(-1)+.35*(logp.exp()*err.abs()).sum(-1))*truth
    event=F.binary_cross_entropy_with_logits(o['event'],truth)
    shape=F.smooth_l1_loss(o['curve'],aux[...,0],beta=.035)
    pose=F.smooth_l1_loss(o['pose'],aux[...,1:]*10.,beta=.20)
    diff=F.smooth_l1_loss(o['flow'],offset,beta=.18,reduction='none').mean(-1)
    flow=(diff*valid).sum()/valid.sum().clamp_min(1)
    mask=F.binary_cross_entropy_with_logits(o['valid'],valid)
    light=(F.smooth_l1_loss(o['spec']*10.,highlight*10.,beta=.07,reduction='none')*valid).mean()
    same=(o['curve'][:paired]-o['curve'][paired:2*paired]).abs().mean()
    return (timing.mean()+1.6*event+11.*shape+2.*same+(.95,1.5,2.1)[mode]*flow+
            .28*mask+.5*pose+(1.4,.9,1.8)[mode]*light)
