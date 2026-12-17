"""Entrenamiento autónomo. El modo de nube acepta solo los paquetes numéricos sintéticos."""
from pathlib import Path
from hashlib import sha256
import json,os,time,sys
import numpy as np
import torch
from red61 import Reader,objective,transform
from sintetico61 import make

BATCH=128
STEPS=6144
EPOCHS=100

def sync(device):
    if device=='cuda':torch.cuda.synchronize()
    if device=='mps':torch.mps.synchronize()

def save(path,net):
    np.savez_compressed(path,**{k:v.detach().cpu().numpy() for k,v in net.state_dict().items()})

def load(path,net):
    with np.load(path,allow_pickle=False) as data:
        net.load_state_dict({k:torch.from_numpy(data[k]) for k in data})
    return net

def train(mode,device,seed,level,steps,data=None,initial=None,batch=BATCH,measure=False):
    torch.manual_seed(seed)
    net=Reader(mode)
    if initial:load(initial,net)
    net=net.to(device)
    if device=='cuda':net.spatial.to(memory_format=torch.channels_last)
    rate=.0012 if initial else .002
    opt=torch.optim.AdamW(net.parameters(),lr=rate,weight_decay=.02,fused=device=='cuda')
    sch=torch.optim.lr_scheduler.OneCycleLR(opt,max_lr=rate,total_steps=steps,pct_start=.09,div_factor=12.)
    history=[]
    tick=time.monotonic()
    loss_acc=torch.zeros((),device=device)
    samples=0
    for i in range(steps):
        if data is None:
            x,y=make(batch,device)
        else:
            a,b=data
            j=torch.randint(len(b),(batch,),device=device)
            x,y=transform(a[j],b[j],level)
        opt.zero_grad(set_to_none=True)
        with torch.autocast(device_type=device,dtype=torch.bfloat16,enabled=device=='cuda'):
            scores,cr=net(x)
            loss=objective(scores,cr,y)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(),1.)
        opt.step()
        sch.step()
        loss_acc+=loss.detach()
        samples+=1
        if i+1 in (8,40,steps) or (i+1)%512==0:
            sync(device)
            elapsed=time.monotonic()-tick
            v=loss_acc.item()/samples
            if not np.isfinite(v):raise ValueError('Pérdida no finita')
            history.append(dict(step=i+1,loss=v,seconds=elapsed,rate=batch*samples/elapsed))
            print('paso',i+1,'media',round(v,4),'secuencias/s',round(history[-1]['rate']),flush=True)
            loss_acc.zero_()
            tick=time.monotonic()
            samples=0
            if measure and i==39:break
    return net,history

def cloud():
    from google.cloud import storage
    assert torch.cuda.is_available()
    torch.set_float32_matmul_precision('high')
    torch.set_num_threads(1)
    n=int(os.environ['CLOUD_RUN_TASK_INDEX'])
    assert 0<=n<3
    bucket=storage.Client(project=os.environ['PILOTO_PROYECTO']).bucket(os.environ['PILOTO_SALIDA'])
    path=Path('/tmp')
    mode=os.environ.get('RONDA','pre')
    assert mode in ['pre','fin']
    print('inicio',mode,n,torch.cuda.get_device_name(0),flush=True)
    info=dict(task=n,phase=mode,gpu=torch.cuda.get_device_name(0),cuda=torch.version.cuda,
              torch=str(torch.__version__),batch=BATCH,models=[])
    def send(f):
        bucket.blob('resultado/'+f.name).upload_from_filename(str(f),if_generation_match=0)
    def fetch(key):
        f=path/Path(key).name
        bucket.blob(key).download_to_filename(str(f))
        return f
    data=initial=None
    steps=STEPS
    if mode=='fin':
        xs=[];ys=[]
        manifest=json.loads((Path(__file__).parent/'datos.json').read_text())
        assert len(manifest)==8
        for i,digest in enumerate(manifest):
            f=fetch(f'datos/entrena{i}.gpu.npz')
            assert sha256(f.read_bytes()).hexdigest()==digest
            with np.load(f,allow_pickle=False) as d:
                xs.append(d['x']);ys.append(d['y'])
        data=tuple(torch.from_numpy(np.concatenate(x)).to('cuda') for x in [xs,ys])
        info['n']=len(data[-1])
        steps=((info['n']+BATCH-1)//BATCH)*EPOCHS
        initial=fetch(f'resultado/pre{n}-0.npz')
    for j in (range(4) if mode=='fin' else [0]):
        seed=61701+n+10*j+100*(mode=='fin')
        # Dos arranques de cero y dos desde el simulador tensorial.
        start=initial if j in (1,3) else None
        level=[0,0,2,2][j]
        a=time.monotonic()
        net,trace=train(n,'cuda',seed,level,steps,data,start)
        sync('cuda')
        duration=time.monotonic()-a
        f=path/f'{mode}{n}-{j}.npz'
        save(f,net)
        send(f)
        info['models'].append(dict(name=f.name,seed=seed,aug=level,pre=bool(start),
            steps=steps,seen=steps*BATCH,seconds=duration,peak=int(torch.cuda.max_memory_allocated()),
            sha256=sha256(f.read_bytes()).hexdigest(),history=trace))
        del net
    f=path/f'{mode}{n}.json'
    f.write_text(json.dumps(info))
    send(f)
    print('completo',mode,n,flush=True)

if __name__=='__main__':
    if 'CLOUD_RUN_TASK_INDEX' in os.environ:cloud()
    elif sys.argv[1:]==['mac']:
        device='mps' if torch.backends.mps.is_available() else 'cpu'
        _,r=train(0,device,61701,0,STEPS,measure=True)
        print(json.dumps(dict(device=device,torch=str(torch.__version__),batch=BATCH,history=r)))
    else:raise SystemExit('Usar mac para medir el entrenamiento local.')
