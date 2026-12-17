"""Escenas tensoriales para aprendizaje y auditoría de componentes con verdad conocida.
El generador de MP4 de la prueba emplea otra geometría, otra óptica y otro códec.
"""
import torch
from torch.nn import functional as F

def blocks(a):
    # [B,T,24,12,3] -> [B,T,6,3,3]. Se conservan colores, no sólo una media.
    return a.reshape(len(a),64,6,4,3,4,3).mean((3,5))

def volume(background,batch,stress=False,intervention=None):
    assert batch%2==0
    n=batch//2
    dev=background.device
    def rand(c=1):return torch.rand(n,1,1,1,c,device=dev)
    def sym(c=1):return rand(c)*2.-1.
    def cat(a):return torch.cat((a,a))
    def vec(*x):return torch.tensor(x,device=dev)
    t=torch.linspace(.35,9.8,64,device=dev)[None,:,None,None,None]
    x=torch.linspace(-1.,1.,12,device=dev)[None,None,None,:,None]
    y=torch.linspace(-1.,1.,24,device=dev)[None,None,:,None,None]
    donor=background[torch.randint(len(background),(n,),device=dev)].float()
    # Textura de un clip sin señal, superpuesta a un dedo con relieve elipsoidal.
    neutral=donor.mean(1,True)
    radius=(.80+.15*rand())
    u=x*radius
    v=(y+.32)*.61
    z=(1.-u.square()-.51*v.square()).clamp_min(.035).sqrt()
    phase=rand()*6.2832
    phase2=rand()*6.2832
    dynamic=(rand()<.80)
    ang=dynamic*(.025+(.20 if stress else .145)*rand())
    yaw=ang*torch.sin((.45+rand()*.82)*t+phase)
    pitch=ang*.68*torch.cos((.51+.84*rand())*t+phase2)
    bend=dynamic*rand()*.90*torch.exp(-t/(.35+1.35*rand()))
    if intervention=='fixed':yaw,pitch,bend=yaw*0.,pitch*0.,bend*0.
    # Rotación inversa de los rayos sobre la parte visible, antes de muestrear la textura.
    ca,sa=yaw.cos(),yaw.sin()
    cb,sb=pitch.cos(),pitch.sin()
    uu=ca*u-sa*z
    zz=sa*u+ca*z
    vv=cb*v+sb*zz
    bump=torch.exp(-(uu.square()+vv.square())/.28)
    pu=uu/radius*(1.+.09*bend*bump)
    pv=vv/.61*(1.+.065*bend*bump)-.32
    grid=torch.cat((pu,pv),-1).reshape(n,64*24,12,2)
    surface=F.grid_sample(neutral[:,0].permute(0,3,1,2),grid,mode='bilinear',
                          padding_mode='border',align_corners=True).permute(0,2,3,1).reshape(n,64,24,12,3)
    # La normal cambia con la pendiente de la deformación local. Luz difusa y especular.
    nx=uu*(1.+.4*bend*bump)
    ny=vv*.5*(1.+.4*bend*bump)
    nz=cb*zz-sb*v
    norm=(nx.square()+ny.square()+nz.square()).clamp_min(.01).rsqrt()
    nx,ny,nz=nx*norm,ny*norm,nz*norm
    shade=1.+.26*(nx-u)+.17*(ny-.5*v)+.20*(nz-z)
    lx=.26*torch.sin(.68*t+phase2)
    ly=.15*torch.cos(t*.54+phase)
    alignment=((nx*lx+ny*ly+nz)/(1.+lx.square()+ly.square()).sqrt()).clamp(0.,1.)
    peak=(6.+3.7*rand()) if stress else (.3+9.2*rand())
    light=alignment.pow(13.+70.*rand())*torch.exp(-.5*((t-peak)/(.55+2.3*rand())).square())
    spec=light*(rand()<.7)*(.025+(.46 if stress else .31)*rand())*(1.+.085*sym(3))
    if intervention=='dull':spec=0.*spec
    wb=(.021*sym(3)*torch.exp(-t/1.45)+.012*sym()*torch.sin(t*.83+phase))
    # Tiempo verdadero continuo en la coordenada material previa a la proyección.
    ytrue=torch.where(rand()<.62,6.+rand()*3.5,1.+8.45*rand())
    tau=.40*rand()
    p=.66+1.48*rand()
    family=rand()
    delay=.09+.25*rand()
    start=.16+.37*rand()
    age=(t+.075*sym()).clamp_min(0.)
    def curve(goal):
        s=((age-tau).relu()/(goal-tau))
        a=.5+.23*frac
        biexp=a*(.008**s)+(1.-a)*((.10-.008*a)/(1.-a))**s
        fast=torch.exp(-2.302585093*s.pow(p))
        q=(s-(s-start).relu().minimum(delay))/(1.-delay)
        paused=torch.exp(-2.302585093*q.pow(p))
        return torch.where(family<.25,biexp,torch.where(family<.50,paused,fast))
    frac=rand()
    valid=curve(ytrue)
    floor=.101+.075*rand().square()
    kind=rand()
    neg=torch.where(kind<.46,torch.maximum(valid,floor),
         torch.where(kind<.69,floor+(1.-floor)*curve(1.2+rand()*5.5),
         torch.where(kind<.9,curve(10.1+rand()*4.5),valid*0.)))
    # Ambos miembros comparten la misma cámara, reflectancia especular y trayectoria.
    a=uu-.17*sym()
    b=vv-.09*sym()
    weight=torch.exp(-.5*((a/(.3+rand()*.32)).square()+(b/(.26+rand()*.22)).square()))
    axis=vec(.81,1.,.17)+sym(3)*.135
    amp=(13.+rand()*29.)*weight*axis*(y<.36)
    power=1.9+.6*rand()
    lin=(surface/255.).clamp_min(.01).pow(power)
    irradiance=lin*shade.clamp(.6,1.4)
    def encode(rgb):return 255.*rgb.clamp(.00001,1.).pow(1./power)
    matte=encode(irradiance)
    glossy=encode(irradiance+spec)
    common=encode((irradiance+spec)*(1.+wb))
    # Contrafactuales telescópicos. Su suma reconstruye exactamente la imagen sin ruido.
    def blood(d):
        stain=(((surface+amp*d)/255.).clamp_min(.01).pow(power)-lin)
        return encode(((lin+stain)*shade+spec)*(1.+wb))-common
    motion=matte-neutral
    reflection=glossy-matte
    global_change=common-glossy
    camera_noise=(donor-neutral)*rand()*.55
    artifact=torch.randn(n,64,6,3,3,device=dev).repeat_interleave(4,2).repeat_interleave(4,3)
    noise=camera_noise+artifact*(.25+1.3*rand())+torch.randn_like(donor)*(.25+1.4*rand())
    a,b=blood(valid),blood(neg)
    images=torch.cat((common+noise+a,common+noise+b)).round().clamp(0.,255.)
    components=torch.stack((torch.cat((blocks(a),blocks(b))),cat(blocks(reflection)),
                            cat(blocks(motion)),cat(blocks(global_change))),2)
    angles=torch.cat((yaw,pitch,bend),-1).reshape(n,64,3)
    target=torch.cat((ytrue,-torch.ones_like(ytrue))).flatten()
    deficit=torch.cat((valid,neg)).reshape(batch,64)
    return images,target,deficit,cat(angles),components
