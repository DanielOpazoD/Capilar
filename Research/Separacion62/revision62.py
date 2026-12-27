"""Segunda intervención de entrenamiento. Penalizar explícitamente confusiones entre componentes."""
from pathlib import Path
from hashlib import sha256
import os,time,json
import torch,numpy as np
from torch.nn import functional as F
from trabajo62 import BATCH,clips,sync,read_model,write_model,diagnostic
from separador62 import loss,center
from mundo62 import blocks,volume

def matching(files):
    """Índices relativos a escenas nulas, sin identificadores ni videos adicionales."""
    pos=[]
    for name in files:
        rows=json.loads(name.with_suffix('.json').read_text())
        with np.load(name.with_suffix('.npz'),allow_pickle=False) as z:
            r=[rows[i] for i in z['index']]
        lookup={v['seed']:i for i,v in enumerate(r) if v['kind']=='nulo'}
        offset=len(pos)
        for item in r:
            k=lookup.get(item['seed'])
            if k is None or abs(r[k]['onset']-item['onset'])>.055:pos.append(-1)
            else:pos.append(k+offset)
    return pos

def donor_set(blank):
    n=len(blank)
    # Incluir fondos muy lisos donde la orientación no se identifica por textura.
    tone=torch.rand(n,1,1,1,3,device=blank.device)*50.+blank.new_tensor([60.,85.,130.])
    white=tone+torch.randn_like(blank.float())*1.9
    return torch.cat((blank.float(),white[:n//2].round()))

def paired_mp4(data,pairs,n,device):
    x,y,aux,cut=data
    pool,lookup=pairs
    ids=pool[torch.randint(len(pool),(n,),device=device)]
    b=x[ids].float()
    blank=x[lookup[ids]].float()
    target=blocks(b-blank)
    # La referencia nula se usa solo para la pérdida, no para construir la entrada.
    q=aux[ids]
    b=b+torch.randn_like(b)*.7
    return (b.clamp(0.,255.),y[ids],q[:,:,0],q[:,:,1:]),target

class Output:
    mode=2
    def __init__(self,net):self.net=net
    def __call__(self,x):
        self.out=self.net(x)
        return self.out

def adapt(index,model,blank,data,pos,steps=9216,batch=BATCH,warm=4096):
    device=blank.device
    torch.manual_seed(629700+index)
    model.train().to(device)
    if device.type=='cuda':model.spatial.to(memory_format=torch.channels_last)
    teacher=Output(model)
    optimizer=torch.optim.AdamW(model.parameters(),lr=.00065,weight_decay=.015,fused=device.type=='cuda')
    plan=torch.optim.lr_scheduler.OneCycleLR(optimizer,.0007,total_steps=steps,pct_start=.07)
    history=[];total=torch.zeros((),device=device);count=generated=pairs=0
    matte=donor_set(blank)
    refs=((pos>=0).nonzero().flatten(),pos)
    now=time.monotonic()
    for i in range(steps):
        optimizer.zero_grad(set_to_none=True)
        rendered=(i<warm or i%(3,4,2)[index]==0)
        matched=not rendered and index!=0 and i%5<2
        if rendered:
            args=volume(matte,batch,stress=i%2==1)
            generated+=batch
        elif matched:
            args,target=paired_mp4(data,refs,batch,device)
            pairs+=batch
        else:args=clips(data,batch,index,device)
        with torch.autocast(device_type=device.type,dtype=torch.bfloat16,enabled=device.type=='cuda'):
            err=loss(teacher,*args,paired=rendered)
            _,_,d,angles,maps=teacher.out
            if rendered:
                reference=args[-1]
                delta=center(maps-reference)
                # Igualar el CAMBIO de cada pase, no solo su nivel o la suma.
                change=delta.abs().mean((0,1,3,4,5))
                err=err+(change*change.new_tensor([.34,.35,1.05,.82])).sum()
                # Dos escenas distintas deben conservar los mismos campos de perturbación.
                a,b=maps[:,:,1:].chunk(2)
                err=err+.21*(a-b).abs().mean()
                truth=args[3]
                norm=truth.new_tensor([8.,10.,2.])
                err=err+.28*(angles-truth*norm).abs().mean()
            if matched:
                # La recompresión y pequeñas diferencias de registro producen ruido en el blanco.
                residual=center(maps[:,:,0]-target)
                err=err+.30*F.smooth_l1_loss(residual,torch.zeros_like(residual),beta=2.)
            if index==2:
                known=args[2]
                close=(known>=0.)&(known<.22)
                err=err+3.*((d-known).abs()*close).mean()
        err.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(),1.)
        optimizer.step();plan.step()
        total+=err.detach();count+=1
        if i+1 in (8,40,steps) or (i+1)%1024==0:
            sync(device.type)
            value=total.item()/count
            elapsed=time.monotonic()-now
            if not np.isfinite(value):raise ValueError('Pérdida no finita')
            history.append(dict(step=i+1,loss=value,seconds=elapsed,rate=count*batch/elapsed))
            print('paso',index,i+1,'pérdida',round(value,4),'sec/s',round(history[-1]['rate']),flush=True)
            count=0;total.zero_();now=time.monotonic()
    return history,generated,pairs

def cloud():
    from google.cloud import storage
    assert torch.cuda.is_available() and os.environ['RONDA']=='rev'
    torch.set_float32_matmul_precision('high')
    torch.set_num_threads(1)
    n=int(os.environ['CLOUD_RUN_TASK_INDEX'])
    assert 0<=n<3
    print('inicio rev',n,torch.cuda.get_device_name(0),flush=True)
    bucket=storage.Client(project=os.environ['PILOTO_PROYECTO']).bucket(os.environ['PILOTO_SALIDA'])
    tmp=Path('/tmp')
    def fetch(name):
        f=tmp/Path(name).name
        bucket.blob(name).download_to_filename(str(f))
        return f
    def push(f):
        bucket.blob('resultado/'+f.name).upload_from_filename(str(f),if_generation_match=0)
    folder=Path(__file__).parent
    manifest=json.loads((folder/'datos62.json').read_text())
    sources=[];xs=[];ys=[];aux=[]
    for item in manifest:
        f=fetch('datos/'+item['name'])
        assert sha256(f.read_bytes()).hexdigest()==item['sha256']
        with np.load(f,allow_pickle=False) as z:
            a=z['x'];b=z['y']
            sources.append(a[item['blank']])
            xs.append(a);ys.append(b)
            aux.append(z['aux'] if 'aux' in z else np.full((len(a),64,4),-9.,'f'))
    def gpu(v):return torch.from_numpy(np.concatenate(v)).to('cuda')
    blank=gpu(sources)
    data=(gpu(xs),gpu(ys),gpu(aux),sum(map(len,ys[:-1])))
    pos=torch.tensor(json.loads((folder/'pares62.json').read_text()),device='cuda')
    assert len(pos)==len(data[1]) and (data[1][pos[pos>=0]]<0.).all()
    initial=fetch('resultado/pre2-0.npz')
    ref=json.loads(fetch('resultado/pre2.json').read_text())
    assert sha256(initial.read_bytes()).hexdigest()==ref['models'][0]['sha256']
    model=read_model(initial,2)
    start=time.monotonic()
    trace,generated,pairs=adapt(n,model,blank,data,pos)
    sync('cuda')
    duration=time.monotonic()-start
    f=tmp/f'rev{n}-0.npz'
    write_model(f,model);push(f)
    m=dict(name=f.name,steps=trace[-1]['step'],seen=trace[-1]['step']*BATCH,pairedMP4=pairs,
           generated=generated,seconds=duration,history=trace,seed=629700+n,peak=int(torch.cuda.max_memory_allocated()),
           sha256=sha256(f.read_bytes()).hexdigest(),diagnostic=diagnostic(model,'cuda'))
    info=dict(task=n,phase='rev',batch=BATCH,backgrounds=len(blank),n=sum(map(len,ys)),torch=str(torch.__version__),
              cuda=str(torch.version.cuda),gpu=torch.cuda.get_device_name(0),models=[m])
    f=tmp/f'rev{n}.json';f.write_text(json.dumps(info,allow_nan=False));push(f)
    print('completo rev',n,flush=True)

if __name__=='__main__':cloud()
