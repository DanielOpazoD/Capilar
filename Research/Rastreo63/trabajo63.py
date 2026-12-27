"""Entrenar tres modelos en paralelo. Solo recortes simulados y etiquetas de entrenamiento."""
from hashlib import sha256
from pathlib import Path
import os,json,time
import numpy as np
import torch
from modelo63 import Tracker,criterion
from torch.nn import functional as F

BATCH=64
def data(files,device):
    all_data=[]
    ids=[]
    start=0
    for f,meta in files:
        assert sha256(f.read_bytes()).hexdigest()==meta['sha']
        with np.load(f,allow_pickle=False) as z:
            assert z['z'].shape==(len(z['y']),64,32,24,3)
            assert np.all(z['y'][meta['blank']]<0)
            ids.extend(start+i for i in meta['blank'])
            start+=len(z['y'])
            all_data.append(dict(z))
    tensors={k:torch.from_numpy(np.concatenate([v[k] for v in all_data])).to(device) for k in all_data[0]}
    return tensors,torch.tensor(ids,device=device)

def sample(data,blank,grid,stage,variant,b=BATCH):
    dev=blank.device
    n=b//8
    synth=b//2 if stage=='pre' else [0,b//4,b//8][variant]
    def idx(k,l):return torch.randint(l,(k,),device=dev)
    orig=idx(b-n-synth,len(data['y']))
    ids=torch.cat([orig[:n],orig,blank[idx(synth,len(blank))]])
    z=data['z'][ids].float()
    y=data['y'][ids]
    offset=data['offset'][ids].float()/32.
    aux=data['aux'][ids]
    valid=data['valid'][ids].float()
    spec=data['highlight'][ids].float()/500.
    t,u,v,gx,gy=grid
    if synth:
        def r():return torch.rand(synth,1,device=dev)
        goal=torch.where(r()<.55,6.+3.55*r(),1.1+8.4*r())
        lag=.32*r()
        age=((t+.12*(r()-.5)-lag)/(goal-lag)).relu()
        p=.69+1.16*r()
        wait=r()*.24
        a=torch.where(r()<.27,(age-(age-.23-.32*r()).relu().minimum(wait))/(1.-wait),age)
        base=torch.exp(-2.302585*a.pow(p))
        floor=.1005+.086*r().square()
        neg=torch.where(r()<.64,base.maximum(floor),floor+(1.-floor)*base)
        pos=r()<.64
        curve=torch.where(pos,base,neg)
        y[-synth:]=torch.where(pos,goal,-1.).flatten()
        aux[-synth:,:,0]=curve
        # Blanqueo añadido en la coordenada transportada, independiente del destello del donante.
        flow=offset[-synth:,:,1:4,1:5].mean((2,3))
        dx=(u-(flow[...,0]+r()*2.-1.)[:,:,None,None])/(3.5+3.*r()[:,:,None,None])
        dy=(v-(flow[...,1]+r()*2.-1.)[:,:,None,None])/(3.8+2.8*r()[:,:,None,None])
        w=(-.5*(dx.square()+dy.square())).exp()
        axis=torch.stack((.70+.23*r(),.94+.12*r(),.08+.21*r()),-1)
        z[-synth:]+=w[...,None]*((14.+26.*r())*curve)[:,:,None,None,None]*axis[:,:,None,None,:]
    def r():return torch.rand(b,1,device=dev)
    # Primer par con idéntico estado, distinta contaminación. El resto varía cámara y óptica.
    peak=1.1+8.3*r()
    age=t-peak
    x=(r()-.5)*9.+(r()-.5)*age*4.
    y0=(r()-.5)*8.+2.*torch.sin(age+r()*6.28)
    k=(.6+1.2*r())
    amp=(.035+.31*r())*(r() < (.43 if stage=='pre' else [.17,.35,.57][variant]))
    amp[:n]=0.
    amp[n:2*n]=.12+.24*r()[:n]
    light=amp*(-.5*(age/k).square()).exp()
    def beam(a,c):
        e=(a-x[:,:,None,None]).square()+(c-y0[:,:,None,None]).square()
        return light[:,:,None,None]*(-e*.045).exp()
    added=beam(u,v)
    spec=spec+beam(gx+offset[...,0],gy+offset[...,1])
    rgb=(z/255.).clamp(.003,1.).pow(2.2)
    rgb+=added[...,None]*(.93+.14*torch.rand(b,1,1,1,3,device=dev))
    rgb*=.91+.18*torch.rand(b,1,1,1,3,device=dev)
    z=rgb.clamp(.0001,1.).pow((.425+.065*r())[:,:,None,None,None])*255.
    z=(z+torch.randn_like(z)*(.25+1.6*r())[:,:,None,None,None]).round().clamp(0.,255.)
    return z,y,aux,offset,valid,spec,n

def coords(device):
    def t(a,b,n):return torch.linspace(a,b,n,device=device)
    return (t(.35,9.8,64)[None],t(-11.5,11.5,24)[None,None,None,:],t(-9.5,21.5,32)[None,None,:,None],
            t(-10,10,6)[None,None,None,:],t(-8,20,8)[None,None,:,None])

def load(net,path):
    with np.load(path,allow_pickle=False) as z:net.load_state_dict({k:torch.from_numpy(z[k]) for k in z.files})
    return net

def train(dataset,mode,stage,variant,device,initial=None,steps=None,b=BATCH):
    seed=630011+mode*97+variant+(300 if stage=='fin' else 0)
    torch.manual_seed(seed)
    net=Tracker(mode)
    if initial is not None:load(net,initial)
    net=net.to(device,memory_format=torch.channels_last).train()
    steps=steps or (6900 if stage=='pre' else 2250)
    opt=torch.optim.AdamW(net.parameters(),lr=.0006,weight_decay=.018,fused=device=='cuda')
    schedule=torch.optim.lr_scheduler.OneCycleLR(opt,.0013 if stage=='pre' else [.00026,.00043,.00036][variant],
                                                  steps,pct_start=.09)
    history=[]
    sums=torch.zeros(3,device=device)
    mark=time.monotonic()
    grid=coords(device)
    last=0
    for j in range(1,steps+1):
        z,y,aux,off,v,h,n=sample(*dataset,grid,stage,variant,b)
        opt.zero_grad(set_to_none=True)
        with torch.autocast(device_type=device,dtype=torch.bfloat16,enabled=device=='cuda'):
            out=net(z)
        loss=criterion(out,y,aux,off,v,h,mode,n)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(),1.5)
        opt.step()
        schedule.step()
        with torch.no_grad():
            sums+=torch.stack([loss,((out['flow']-off).abs().mean(-1)*v).sum()/v.sum().clamp_min(1),
                               (out['curve']-aux[...,0]).abs().mean()])
        if j%500==0 or j in (10,steps):
            a,e,c=(sums/(j-last)).tolist()
            assert np.isfinite(a)
            dt=time.monotonic()-mark
            history.append(dict(step=j,loss=a,flow=e,curve=c,rate=(j-last)*b/dt))
            print(stage,mode,variant,j,round(a,4),round(e,4),round(c,4),round(history[-1]['rate']),flush=True)
            last=j
            sums.zero_()
            mark=time.monotonic()
    return net,history,seed

def cloud():
    from google.cloud import storage
    assert torch.cuda.is_available()
    torch.set_float32_matmul_precision('high')
    torch.set_num_threads(1)
    n=int(os.environ['CLOUD_RUN_TASK_INDEX'])
    stage=os.environ.get('RONDA','pre')
    assert 0<=n<3 and stage in ('pre','fin')
    print('inicio',stage,n,torch.cuda.get_device_name(0),flush=True)
    bucket=storage.Client(project=os.environ['PILOTO_PROYECTO']).bucket(os.environ['PILOTO_SALIDA'])
    tmp=Path('/tmp')
    def fetch(name):
        f=tmp/Path(name).name
        bucket.blob(name).download_to_filename(str(f))
        return f
    def push(f):bucket.blob('resultado/'+f.name).upload_from_filename(str(f),if_generation_match=0)
    size=3 if stage=='pre' else 8
    manifest=json.loads((Path(__file__).parent/f'datos{size}.json').read_text())
    assert len(manifest)==size
    dataset=data([(fetch('datos/'+d['name']),d) for d in manifest],'cuda')
    initial=None
    if stage=='fin':
        initial=fetch(f'resultado/pre{n}-0.npz')
        ref=json.loads(fetch(f'resultado/pre{n}.json').read_text())
        assert sha256(initial.read_bytes()).hexdigest()==ref['models'][0]['sha256']
    info=dict(task=n,phase=stage,batch=BATCH,backgrounds=len(dataset[1]),n=len(dataset[0]['y']),
              torch=str(torch.__version__),cuda=str(torch.version.cuda),gpu=torch.cuda.get_device_name(0),models=[])
    for v in ([0] if stage=='pre' else [0,1,2]):
        t=time.monotonic()
        model,trace,seed=train(dataset,n,stage,v,'cuda',initial)
        torch.cuda.synchronize()
        duration=time.monotonic()-t
        f=tmp/f'{stage}{n}-{v}.npz'
        np.savez_compressed(f,**{k:x.cpu().numpy() for k,x in model.state_dict().items()})
        push(f)
        info['models'].append(dict(name=f.name,steps=trace[-1]['step'],seen=trace[-1]['step']*BATCH,
           seconds=duration,history=trace,seed=seed,peak=int(torch.cuda.max_memory_allocated()),
           sha256=sha256(f.read_bytes()).hexdigest()))
        del model
    f=tmp/f'{stage}{n}.json'
    f.write_text(json.dumps(info,allow_nan=False))
    push(f)
    print('completo',stage,n,flush=True)

if __name__=='__main__':cloud()
