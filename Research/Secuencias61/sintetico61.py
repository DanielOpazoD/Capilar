"""Generación tensorial auxiliar sobre GPU. No se usa para medir la ganancia."""
import torch

def make(n,device):
    def rand(c=1):
        return torch.rand(n,1,1,1,c,device=device)
    def sym(c=1):
        return 2.*rand(c)-1.
    def noise(t,h,w,c=1):
        return torch.randn(n,t,h,w,c,device=device)
    # Escala temporal de T90 exacta en el campo latente de este modelo simplificado.
    # El blanco de un control es una clase separada, jamás una duración de cero.
    t=torch.linspace(.35,9.8,64,device=device)[None,:,None,None,None]
    xx=torch.linspace(-1.,1.,12,device=device)[None,None,None,:,None]
    yy=torch.linspace(-1.,2.2,24,device=device)[None,None,:,None,None]
    typ=rand()
    goal=torch.where(rand()<.57,6.+3.65*rand(),.85+8.8*rand())
    active=typ<.09
    window=torch.where(active,10.08+rand()*5.,goal)
    bias=.08*sym()
    u=((t+bias)/window).clamp_min(0.)
    bend=.72+1.32*rand()
    v=.22+.4*rand()
    pause=(rand()<.13)*(.075+.18*rand())
    z=(u-torch.minimum((u-v).relu(),pause))/(1.-pause)
    simple=torch.exp(-2.30258509*z.pow(bend))
    # La mezcla también vale 0,1 en u=1.
    a=.52+.22*rand()
    d=.012+.045*rand()
    mix=a*d.pow(z)+(1.-a)*((.10-a*d)/(1.-a)).pow(z)
    left=torch.where(rand()<.24,mix,simple)
    stop=.103+.055*rand().square()
    left=torch.where((typ>=.09)&(typ<.215),torch.maximum(left,stop),left)
    left=torch.where((typ>=.215)&(typ<.30),stop+(1.-stop)*left,left)
    left=torch.where((typ>=.30)&(typ<.38),torch.zeros_like(left),left)
    # Tejido y microdesplazamiento del campo observado, con la falange debajo.
    phase=6.28*rand()
    dx=.25*sym()+.065*sym()*torch.sin(t*1.1+phase)
    dy=.24*sym()+.065*sym()*torch.cos(t*.95+phase)
    r=((xx-dx)/(.38+.38*rand())).square()+((yy-dy)/(.35+.48*rand())).square()
    mask=torch.exp(-.55*r)*(yy<1.1)
    skin=(.72+rand()*.54)*torch.tensor([94.,115.,172.],device=device)+sym(3)*11.
    field=skin*(1.-.15*xx.square()-.025*yy)+noise(1,24,12)*2.
    axis=torch.tensor([.79,1.,.155],device=device)+sym(3)*.135
    amount=(12.+rand()*32.)*axis*mask
    tissue=field+amount*left*(1.+sym()*.12*(1.-left))
    # Reflejo móvil, luz ambiente, respuesta de cámara y ruido correlacionado.
    light=.035*sym()*torch.exp(-t/(.8+rand()*3.))+.012*sym()*torch.sin(.94*t+phase)
    wb=.032*sym(3)*torch.exp(-t/(.5+rand()*2.))
    spotx=sym()+sym()*.16*(t-4.)
    spoty=sym()+sym()*.06*(t-6.)
    radius=.04+.34*rand()
    spot=torch.exp(-((xx-spotx).square()+(yy-spoty).square())/radius)
    envelope=torch.exp(-((t-10.*rand())/(.75+4.*rand())).square())
    shine=(rand()<.58)*spot*envelope*rand()*(65.+8.*sym(3))
    camera=tissue*(1.+light+wb)+shine+noise(64,1,1,3)*(.1+.42*rand())
    artifact=noise(64,6,3,3).repeat_interleave(4,2).repeat_interleave(4,3)
    x=camera+artifact*(.38+rand()*1.85)+noise(64,24,12,3)*(.4+1.8*rand())
    x=torch.floor(x.clamp(0.,255.)+.5)
    return x,torch.where(typ>=.38,goal,-torch.ones_like(goal)).flatten()
