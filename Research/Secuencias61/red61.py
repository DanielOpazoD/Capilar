"""Redes de 64 imágenes. Toda la información de entrada está en los píxeles."""
import math
import torch
from torch import nn
from torch.nn import functional as F

N=100
DIM=96

class Temporal(nn.Module):
    def __init__(self,d):
        super().__init__()
        self.fn=nn.Sequential(nn.Conv1d(DIM,DIM,5,padding=2*d,dilation=d,bias=False),
              nn.BatchNorm1d(DIM),nn.SiLU(),nn.Dropout(.09),nn.Conv1d(DIM,DIM,1))
    def forward(self,x):
        return x+self.fn(x)

def codec(x,mode):
    # BGR. El último tramo centra los mapas en el tiempo sin declararlo meseta.
    a=(x.float()+8.).log()
    b=a-a[:,-9:].mean(1,keepdim=True)
    u=b[:,:,:16]
    baseline=b[:,:,16:].mean((2,3),keepdim=True)
    v=u-baseline
    tone=(a[:,:,:16]-4.87)*1.5
    if mode==0:
        return torch.cat((tone,u*14.,v[...,1:2]*12.,(u[...,2:]-u[...,1:2])*16.),-1).clamp(-4.,4.)
    if mode==1:
        diff=u-torch.cat((u[:,:1],u[:,:-1]),1)
        return torch.cat((v*17.,u*14.,tone[...,1:2],(diff[...,2:]-diff[...,1:2])*16.),-1).clamp(-4.,4.)
    # Contrastes cromáticos y cambio de nivel con y sin corrección común.
    c=u[...,2:3]-u[...,1:2]
    h=v[...,2:3]-v[...,1:2]
    return torch.cat((c*20.,h*20.,(v[...,:1]-v[...,2:])*17.,(u[...,:1]-u[...,2:])*17.,
                      u.mean(-1,True)*14.,v.mean(-1,True)*14.,tone[...,1:2],
                      (tone[...,2:]-tone[...,1:2])*.75),-1).clamp(-4.,4.)

def block(i,o,s):
    return nn.Sequential(nn.Conv2d(i,o,3,stride=s,padding=1,bias=False),nn.BatchNorm2d(o),nn.SiLU())

class Reader(nn.Module):
    def __init__(self,mode):
        super().__init__()
        self.mode=mode
        self.spatial=nn.Sequential(block(8,32,2),block(32,48,2),block(48,64,1))
        self.attn=nn.Conv2d(64,1,1)
        self.pre=nn.Sequential(nn.Conv1d(128,DIM,1),nn.BatchNorm1d(DIM),nn.SiLU())
        self.time=nn.Sequential(*(Temporal(d) for d in ([1,2,4,8,12] if mode==0 else [1,2,4])))
        if mode:
            self.position=nn.Parameter(torch.randn(1,64,DIM)*.035)
            self.tr=nn.TransformerEncoder(nn.TransformerEncoderLayer(DIM,4,192,.10,batch_first=True,
                    norm_first=True,activation='gelu'),2,enable_nested_tensor=False)
        self.out=nn.Sequential(nn.LayerNorm(DIM),nn.Linear(DIM,48),nn.SiLU(),nn.Linear(48,1))
        self.summary=nn.Sequential(nn.LayerNorm(4*DIM),nn.Linear(4*DIM,192),nn.SiLU(),nn.Dropout(.18),
                                   nn.Linear(192,N+1))
    def forward(self,x):
        b=x.shape[0]
        a=codec(x,self.mode).flatten(0,1).permute(0,3,1,2)
        z=self.spatial(a)
        w=self.attn(z).flatten(2).softmax(-1)
        p=z.flatten(2)
        v=torch.cat(((p*w).sum(-1),p.mean(-1)),1).view(b,64,-1)
        t=self.time(self.pre(v.transpose(1,2))).transpose(1,2)
        if self.mode:
            t=self.tr(t+self.position)
        # Puntuaciones locales + una distribución global de los 100 tiempos.
        loc=F.interpolate(self.out(t).transpose(1,2),size=N,mode='linear',align_corners=False).squeeze(1)
        g=self.summary(t.reshape(b,4,16,-1).mean(2).flatten(1))
        return g[:,:N]+loc,g[:,N]

def objective(score,event,y):
    # Distribución discreta con masa sin cruce. No hay T90 numérico para los controles.
    yes=(y>0).float()
    center=(torch.arange(N,device=y.device)+.5)*.10
    tgt=(-.5*((center[None]-y[:,None])/.17)**2).softmax(1)
    prob=score.float().softmax(1)
    nll=-(tgt*score.float().log_softmax(1)).sum(1)
    crps=(prob.cumsum(1)-tgt.cumsum(1)).square().mean(1)
    tail=F.binary_cross_entropy_with_logits(event.float(),yes,reduction='none')
    return ((nll+3.*crps)*yes+1.65*tail*(1.45-.45*yes)).mean()

def transform(x,y,level):
    # Perturbaciones continuas de cámara, brillo móvil y reloj sin paramétrizar por T90.
    b=len(x)
    def rand(*shape):return torch.rand((b,1,1,1,*shape),device=x.device)
    x=x.float()
    x=torch.where(rand(1)<.5,x.flip(3),x)
    k=torch.arange(64,device=x.device).view(1,64,1,1,1)
    t=k/63.
    if level:
        a=1.+(rand(1)-.5)*.20
        pos=((k+.35*63/9.45)*a-.35*63/9.45).clamp(0.,63.)
        i=pos.long().squeeze(-1).squeeze(-1).squeeze(-1)
        j=torch.arange(b,device=x.device)[:,None]
        x=torch.lerp(x[j,i],x[j,(i+1).clamp_max(63)],pos-pos.floor())
        # Sin convertir controles aún activos en cruces ni extrapolar aceleraciones.
        y=y/a.flatten()
        y=torch.where(y>9.80,-torch.ones_like(y),y)
    x=x*(.88+.24*rand(1)+.055*(rand(3)-.5))
    x=x+(rand(3)-.5)*3.*(torch.sin(7*t+rand(1)*6.28))
    if level==2:
        yy=torch.arange(24,device=x.device).view(1,1,24,1,1)
        xx=torch.arange(12,device=x.device).view(1,1,1,12,1)
        rr=(yy-rand(1)*17.).square()+(xx-rand(1)*12.-(t-.5)*(rand(1)-.5)*22.).square()
        x=x+torch.exp(-rr/(2.+12.*rand(1)))*(rand(1)<.45)*rand(1)*22.
    x=x+torch.randn_like(x)*rand(1)*1.3
    # Abstenerse ante un pulpejo artificialmente congelado o desordenado.
    bad=rand(1)
    order=torch.rand(b,64,device=x.device).argsort(1)
    x=torch.where(bad<.035,x[:,30:31],torch.where(bad<.075,x[torch.arange(b,device=x.device)[:,None],order],x))
    y=torch.where(bad.flatten()<.075,-torch.ones_like(y),y)
    return x.clamp_(0.,255.),y
