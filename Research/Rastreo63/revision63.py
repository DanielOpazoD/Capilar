"""Intervención de entrenamiento. La misma escena con/sin cruce en relojes dilatados."""
from pathlib import Path
from hashlib import sha256
import time,json,os
import torch,numpy as np
from torch.nn import functional as F
from modelo63 import Tracker,criterion
from trabajo63 import BATCH,coords,data,load

def matching(folder):
    pairs=[];start=0
    for k in range(8):
        rows=[r for r in json.loads((folder/f'curso{k}.json').read_text()) if r['reason']=='ok']
        for i,r in enumerate(rows):
            if r['T'] is None:continue
            for j,v in enumerate(rows):
                if v['seed']==r['seed'] and v['T'] is None and abs(r['onset']-v['onset'])<.06:
                    pairs.append([start+i,start+j])
        start+=len(rows)
    return pairs

def retime(clock,dilation):
    # f(t)=t+a*t*(1-t). Monótona para |a|<1. Anclas 0 y 9,80 s.
    return clock+dilation*clock*(1.-clock/9.8)

def inverse(clock,dilation):
    return 2.*clock/(1.+dilation+((1.+dilation).square()-4.*dilation*clock/9.8).clamp_min(.001).sqrt())

def synthesize(data,pairs,grid,n,step,b=BATCH):
    m=b//2
    repeat=m//4
    dev=pairs.device
    def expand(w):return torch.cat([w[:repeat],w])
    def twice(w):return torch.cat([w,w])
    sel=expand(pairs[torch.randint(len(pairs),(m-repeat,),device=dev)])
    ids=sel.T.flatten()
    def r():return torch.rand(b,1,device=dev)
    def rs():return twice(expand(torch.rand(m-repeat,1,device=dev)))
    t,u,v,gx,gy=grid
    a=(rs()*2.-1.)*(.65,.48,.74)[n]*(rs()<.78)
    sj=(retime(t,a)-.35).clamp(0.,9.45)/.15
    l=sj.long().clamp(0,62)
    frac=(sj-l).clamp(0.,1.)
    def warp(key):
        x=data[key]
        low=x[ids[:,None],l].float()
        high=x[ids[:,None],l+1].float()
        return torch.lerp(low,high,frac.reshape(b,64,*([1]*(x.ndim-2))))
    offset=warp('offset')/32.
    aux=warp('aux')
    valid=(warp('valid')>.8).float()
    spec=warp('highlight')/500.
    z=warp('z')/255.
    y=data['y'][ids]
    y=torch.where(y>0.,inverse(y,a[:,0]),y)
    # Los dos estados de recuperación comparten el mismo reflejo artificial. Las réplicas cambian la luz.
    def lamp():return twice(torch.rand(m,1,device=dev))
    age=t-(.9+8.7*lamp())
    x0=6.*(lamp()-.5)+age*(lamp()-.5)*5.
    y0=7.*(lamp()-.5)+torch.sin(age*1.6+lamp()*6.28)
    width=2.2+2.9*lamp()
    envelope=(.05+.36*lamp())*(lamp()<[.45,.3,.58][n])*(-.5*(age/(.4+1.65*lamp())).square()).exp()
    def shine(x,y):
        d2=(x-x0[:,:,None,None]).square()+(y-y0[:,:,None,None]).square()
        return envelope[:,:,None,None]*(-.5*d2/width[:,:,None,None].square()).exp()
    rgb=z.pow(2.2)+shine(u,v)[...,None]
    spec=spec+shine(gx+offset[...,0],gy+offset[...,1])
    gamma=.425+.06*lamp()
    z=rgb.clamp(.001,1.).pow(gamma[:,:,None,None,None])*255.
    z=z*(.94+.12*torch.rand(b,1,1,1,3,device=dev))+torch.randn_like(z)*(.3+1.3*r())[:,:,None,None,None]
    return z.clamp(0.,255.).round(),y,aux,offset,valid,spec,repeat

def train(dataset,pairs,n,device,initial,steps=5800,b=BATCH):
    seed=631009+n
    torch.manual_seed(seed)
    net=Tracker(n)
    if initial:load(net,initial)
    net=net.to(device,memory_format=torch.channels_last).train()
    opt=torch.optim.AdamW(net.parameters(),lr=.0006,weight_decay=.018,fused=device=='cuda')
    schedule=torch.optim.lr_scheduler.OneCycleLR(opt,.00065 if initial else .0013,steps,pct_start=.10)
    history=[];mark=time.monotonic();last=0
    sums=torch.zeros(3,device=device)
    grid=coords(device)
    bins=torch.arange(100,device=device)*.1+.05
    for j in range(1,steps+1):
        z,y,aux,off,v,h,k=synthesize(dataset,pairs,grid,n,j,b)
        opt.zero_grad(set_to_none=True)
        with torch.autocast(device_type=device,dtype=torch.bfloat16,enabled=device=='cuda'):o=net(z)
        loss=criterion(o,y,aux,off,v,h,n,k)
        good,bad=o['event'].chunk(2)
        p=o['time'][:b//2].softmax(1)
        target=(bins>=y[:b//2,None]).float()
        crps=(p.cumsum(1)-target).square().sum(1).mean()*.1
        rank=F.softplus(1.6-good+bad).mean()
        # El tiempo y la curva deben cambiar con la perfusión y resistir el cambio de luminaria.
        invariance=(p[:k].cumsum(1)-p[k:2*k].cumsum(1)).abs().sum(1).mean()*.1
        truth=aux[...,0]
        tail=((o['curve']-truth).abs()*torch.exp(-(truth-.1).abs()*11.)).mean()
        loss=loss+1.5*rank+1.6*crps+.5*invariance+20.*tail
        loss.backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(),1.5)
        opt.step();schedule.step()
        with torch.no_grad():
            sums+=torch.stack([loss,(good<=bad).float().mean(),crps])
        if j%500==0 or j in (10,steps):
            a,e,c=(sums/(j-last)).tolist()
            assert np.isfinite(a)
            dt=time.monotonic()-mark
            history.append(dict(step=j,loss=a,reversed=e,crps=c,rate=(j-last)*b/dt))
            print('rev',n,j,round(a,4),round(e,4),round(c,4),round(history[-1]['rate']),flush=True)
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
    assert 0<=n<3 and os.environ['RONDA']=='rev'
    print('inicio rev',n,torch.cuda.get_device_name(0),flush=True)
    bucket=storage.Client(project=os.environ['PILOTO_PROYECTO']).bucket(os.environ['PILOTO_SALIDA'])
    tmp=Path('/tmp')
    def fetch(name):
        f=tmp/Path(name).name
        bucket.blob(name).download_to_filename(str(f))
        return f
    def push(f):bucket.blob('resultado/'+f.name).upload_from_filename(str(f),if_generation_match=0)
    here=Path(__file__).parent
    manifest=json.loads((here/'datos8.json').read_text())
    dataset,_=data([(fetch('datos/'+d['name']),d) for d in manifest],'cuda')
    pairs=torch.tensor(json.loads((here/'pares63.json').read_text()),device='cuda')
    y=dataset['y']
    assert (y[pairs[:,0]]>0).all() and (y[pairs[:,1]]<0).all()
    initial=fetch(f'resultado/pre{n}-0.npz')
    ref=json.loads(fetch(f'resultado/pre{n}.json').read_text())
    assert sha256(initial.read_bytes()).hexdigest()==ref['models'][0]['sha256']
    info=dict(task=n,phase='rev',batch=BATCH,pairs=len(pairs),n=len(y),torch=str(torch.__version__),
           cuda=str(torch.version.cuda),gpu=torch.cuda.get_device_name(0),models=[])
    t=time.monotonic()
    model,trace,seed=train(dataset,pairs,n,'cuda',initial if n!=2 else None)
    torch.cuda.synchronize()
    duration=time.monotonic()-t
    f=tmp/f'rev{n}-0.npz'
    np.savez_compressed(f,**{k:x.cpu().numpy() for k,x in model.state_dict().items()})
    push(f)
    info['models'].append(dict(name=f.name,steps=trace[-1]['step'],seen=trace[-1]['step']*BATCH,
           seconds=duration,history=trace,seed=seed,peak=int(torch.cuda.max_memory_allocated()),
           sha256=sha256(f.read_bytes()).hexdigest()))
    f=tmp/f'rev{n}.json'
    f.write_text(json.dumps(info,allow_nan=False))
    push(f)
    print('completo rev',n,flush=True)
if __name__=='__main__':cloud()
