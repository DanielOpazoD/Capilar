"""Segunda hipótesis. Contrastar dos películas con idéntica iluminación y distinto final."""
from pathlib import Path
from hashlib import sha256
import os,time,json
import numpy as np
import torch
from torch.nn import functional as F
import secuencia61 as engine
from red61 import objective

N_STEPS=16384

def pair(background,batch):
    assert batch%2==0
    n=batch//2
    device=background.device
    def rand(c=1):
        return torch.rand(n,1,1,1,c,device=device)
    def sym(c=1):
        return 2.*rand(c)-1.
    source=background[torch.randint(len(background),(n,),device=device)].float()
    t=torch.linspace(.35,9.8,64,device=device)[None,:,None,None,None]
    x=torch.linspace(-1.,1.,12,device=device)[None,None,None,:,None]
    y=torch.linspace(-1.,2.1,24,device=device)[None,None,:,None,None]
    goal=torch.where(rand()<.65,6.+3.5*rand(),1.+8.5*rand())
    duration=(t+.06*sym()).clamp_min(0.)
    shape=.72+1.25*rand()
    tau=.45*rand()
    def curve(g):
        z=((duration-tau).relu()/(g-tau))
        a=.65
        short=.008
        mixture=a*short**z+(1.-a)*((.1-a*short)/(1.-a))**z
        return torch.where(family<.26,mixture,torch.exp(-2.302585093*z**shape))
    family=rand()
    valid=curve(goal)
    typ=rand()
    stop=.104+.042*rand().square()
    negative=torch.where(typ<.52,torch.maximum(valid,stop),
               torch.where(typ<.73,stop+(1.-stop)*curve(1.2+rand()*2.8),
               torch.where(typ<.94,curve(10.1+4.*rand()),torch.zeros_like(t))))
    # La propagación cambia el orden espacial sin alterar el déficit medio ponderado.
    u=x-.32*sym()
    v=y-.27*sym()
    spot=(u/(.38+.47*rand())).square()+(v/(.30+.48*rand())).square()
    w=torch.exp(-.5*spot)*(y<1.)
    slope=(u*sym()+v*sym()).tanh()*.34
    slope=slope-(w*slope).sum((2,3),keepdim=True)/w.sum((2,3),keepdim=True)
    coeff=(torch.tensor([.77,1.,.19],device=device)+sym(3)*.15)*(13.+25.*rand())
    amp=w*coeff
    # El fondo es una película nula del banco de aprendizaje, con compresión y movimiento.
    # Se comparte la perturbación dentro de cada par, incluida la cuantización.
    noise=torch.randn(n,64,6,3,3,device=device).repeat_interleave(4,2).repeat_interleave(4,3)
    residual=noise*(.2+rand()*.88)+.38*torch.randn_like(source)
    wb=sym(3)*.013*torch.exp(-t/2.)
    bright=torch.exp(-((u-sym()*.18*(t-5.)).square()+v.square())/(.03+rand()*.16))
    bright=bright*torch.exp(-((t-9.*rand())/(.65+rand()*3.)).square())*rand()*(rand()<.26)*26.
    scene=source*(1.+wb)+residual+bright
    def render(d):
        return (scene+amp*d*(1.+(1.-d)*slope)).round().clamp(0.,255.)
    return torch.cat((render(valid),render(negative))),torch.cat((goal,-torch.ones_like(goal))).flatten()

def rank(scores,logits,y):
    a,b=logits.float().chunk(2)
    return objective(scores,logits,y)+.40*F.softplus(.75-a+b).mean()

def cloud():
    from google.cloud import storage
    assert torch.cuda.is_available()
    torch.set_float32_matmul_precision('high')
    torch.set_num_threads(1)
    n=int(os.environ['CLOUD_RUN_TASK_INDEX'])
    assert 0<=n<3
    bucket=storage.Client(project=os.environ['PILOTO_PROYECTO']).bucket(os.environ['PILOTO_SALIDA'])
    tmp=Path('/tmp')
    docs=json.loads((Path(__file__).parent/'fondos.json').read_text())
    x=[]
    for i,m in enumerate(docs):
        f=tmp/f'entrena{i}.gpu.npz'
        bucket.blob('datos/'+f.name).download_to_filename(str(f))
        assert sha256(f.read_bytes()).hexdigest()==m['sha256']
        with np.load(f,allow_pickle=False) as d:
            assert np.all(d['y'][m['indices']]<0)
            x.append(d['x'][m['indices']])
    pool=torch.from_numpy(np.concatenate(x)).to('cuda')
    engine.make=lambda size,device:pair(pool,size)
    engine.objective=rank
    seed=61881+n
    print('inicio par',n,len(pool),flush=True)
    tick=time.monotonic()
    net,history=engine.train(n,'cuda',seed,0,N_STEPS)
    engine.sync('cuda')
    elapsed=time.monotonic()-tick
    f=tmp/f'par{n}-0.npz'
    engine.save(f,net)
    info=dict(task=n,phase='par',gpu=torch.cuda.get_device_name(0),torch=str(torch.__version__),
              batch=engine.BATCH,backgrounds=len(pool),models=[dict(name=f.name,seed=seed,steps=N_STEPS,
              seen=N_STEPS*engine.BATCH,seconds=elapsed,peak=int(torch.cuda.max_memory_allocated()),
              sha256=sha256(f.read_bytes()).hexdigest(),history=history)])
    g=tmp/f'par{n}.json'
    g.write_text(json.dumps(info))
    for p in (f,g):
        bucket.blob('resultado/'+p.name).upload_from_filename(str(p),if_generation_match=0)
    print('completo par',n,flush=True)

if __name__=='__main__':
    cloud()
