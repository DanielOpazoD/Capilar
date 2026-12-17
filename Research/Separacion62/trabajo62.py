"""Entrenamiento CUDA e intercambio numérico de pesos. Las entradas privadas de evaluación no se montan."""
from pathlib import Path
import time,json,os
from hashlib import sha256
import numpy as np
import torch
from mundo62 import volume,blocks
from separador62 import Separator,loss

BATCH=96
PRE=12288
TUNE=3072
def write_model(f,m):
    np.savez_compressed(f,**{k:v.detach().cpu().numpy() for k,v in m.state_dict().items()})
def read_model(f,mode):
    model=Separator(mode)
    with np.load(f,allow_pickle=False) as data:
        model.load_state_dict({k:torch.from_numpy(data[k]) for k in data.files})
    return model

def clips(data,batch,variant,device):
    x,y,aux,cut=data
    # Mitad de escenas nuevas por lote. El observador no recibe ni los índices ni las etiquetas auxiliares.
    j=torch.cat((torch.randint(cut,(batch//2,),device=device),
                 torch.randint(cut,len(y),(batch-batch//2,),device=device)))
    a=x[j].float()
    b=y[j]
    c=aux[j]
    n=len(a)
    def rnd(ch=1):return torch.rand(n,1,1,1,ch,device=device)
    flip=rnd()<.5
    a=torch.where(flip,a.flip(3),a)
    r=c[:,:,1:].clone()
    r[:,:,0]=torch.where(flip.reshape(n,1)&(r[:,:,0]>-5.),-r[:,:,0],r[:,:,0])
    a=a*(.87+.26*rnd())*(.962+.076*rnd(3))
    t=torch.linspace(0.,1.,64,device=device)[None,:,None,None,None]
    a=a+(rnd(3)-.5)*(2.+variant)*torch.sin(6.28*t+rnd()*6.28)
    a=a+torch.randn_like(a)*rnd()*(.7+.45*variant)
    # Cortes artificiales sin evidencia temporal. Excluir también la supervisión de pose y de curva.
    bad=rnd()<.045
    a=torch.where(bad,a[:,30:31],a)
    d=torch.where(bad.reshape(n,1),-1.,c[:,:,0])
    return a.clamp_(0.,255.),torch.where(bad.reshape(n),-1.,b),d,torch.where(bad.reshape(n,1,1),-9.,r)

def sync(device):
    if device=='cuda':torch.cuda.synchronize()
    if device=='mps':torch.mps.synchronize()

def train(mode,device,seed,blank,data=None,initial=None,variant=0,steps=None,batch=BATCH,bench=False):
    torch.manual_seed(seed)
    pre=data is None
    steps=steps or (PRE if pre else TUNE)
    model=Separator(mode) if initial is None else read_model(initial,mode)
    model.to(device)
    if device=='cuda':model.spatial.to(memory_format=torch.channels_last)
    rate=.00175 if pre else .00074
    optimizer=torch.optim.AdamW(model.parameters(),lr=rate,weight_decay=.018,fused=device=='cuda')
    plan=torch.optim.lr_scheduler.OneCycleLR(optimizer,rate,total_steps=steps,pct_start=.085)
    history=[];total=torch.zeros((),device=device);count=0;generated=0
    now=time.monotonic()
    for i in range(steps):
        optimizer.zero_grad(set_to_none=True)
        # Mantener prácticas supervisadas en el ajuste para evitar olvidar la separación.
        synthetic=pre or (i%(6,3,2)[variant]==0)
        if synthetic:
            args=volume(blank,batch,stress=(variant==2 or i%5==0))
            generated+=batch
        else:args=clips(data,batch,variant,device)
        with torch.autocast(device_type=device,dtype=torch.bfloat16,enabled=device=='cuda'):
            err=loss(model,*args,paired=synthetic)
        err.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(),1.)
        optimizer.step()
        plan.step()
        total+=err.detach()
        count+=1
        if i+1 in (8,40,steps) or (i+1)%1024==0:
            sync(device)
            elapsed=time.monotonic()-now
            value=total.item()/count
            if not np.isfinite(value):raise ValueError('Pérdida no finita')
            history.append(dict(step=i+1,loss=value,seconds=elapsed,rate=count*batch/elapsed))
            print('paso',mode,variant,i+1,'pérdida',round(value,4),'sec/s',round(history[-1]['rate']),flush=True)
            if bench and i==39:break
            count=0;total.zero_();now=time.monotonic()
    return model,history,generated

@torch.inference_mode()
def diagnostic(net,device,n=48):
    # Unidades artificiales de auditoría con nuevas texturas, sin tomar fondos MP4 del entrenamiento.
    net.eval()
    torch.manual_seed(622990)
    background=(torch.rand(n,1,1,1,3,device=device)*35.+torch.tensor([72.,98.,151.],device=device)
                +torch.randn(n,64,24,12,3,device=device)*1.6).round()
    metrics=[]
    for i in range(12):
        torch.manual_seed(622002+i)
        images,y,d,pose,fields=volume(background,n,stress=True)
        s,c,u,a,maps=net(images)
        angle=a/a.new_tensor([8.,10.,2.])
        raw=blocks(images)
        def center(q):return q-q.mean(1,keepdim=True)
        null=center(raw)
        residual=center(raw-maps.sum(2))
        row=[(u-d).abs().mean(),null.abs().mean(),residual.abs().mean()]
        for j in range(4):
            row.extend([center(fields[:,:,j]).abs().mean(),center(fields[:,:,j]-maps[:,:,j]).abs().mean()])
        for j in range(3):
            row.extend([pose[:,:,j].abs().mean(),(angle[:,:,j]-pose[:,:,j]).abs().mean()])
        # Estabilidad al quitar exactamente un factor manteniendo las mismas curvas y el mismo ruido.
        for toggle in ('fixed','dull'):
            torch.manual_seed(622002+i)
            alt,yy,dd,_,_=volume(background,n,stress=True,intervention=toggle)
            assert torch.equal(y,yy) and torch.equal(d,dd)
            alt_out=net(alt)
            row.extend([(alt_out[2]-u).abs().mean(),(alt_out[1].sigmoid()-c.sigmoid()).abs().mean()])
        metrics.append(torch.stack(row))
    return torch.stack(metrics).mean(0).cpu().tolist()

def cloud():
    from google.cloud import storage
    assert torch.cuda.is_available()
    torch.set_float32_matmul_precision('high')
    torch.set_num_threads(1)
    n=int(os.environ['CLOUD_RUN_TASK_INDEX'])
    assert 0<=n<3
    stage=os.environ.get('RONDA','pre')
    assert stage in ('pre','fin')
    print('inicio',stage,n,torch.cuda.get_device_name(0),flush=True)
    bucket=storage.Client(project=os.environ['PILOTO_PROYECTO']).bucket(os.environ['PILOTO_SALIDA'])
    tmp=Path('/tmp')
    def fetch(name):
        f=tmp/Path(name).name
        bucket.blob(name).download_to_filename(str(f))
        return f
    def push(f):
        bucket.blob('resultado/'+f.name).upload_from_filename(str(f),if_generation_match=0)
    manifest=json.loads((Path(__file__).parent/'datos62.json').read_text())
    assert len(manifest)==9
    sources=[];xs=[];ys=[];aux=[]
    for item in manifest:
        f=fetch('datos/'+item['name'])
        assert sha256(f.read_bytes()).hexdigest()==item['sha256']
        with np.load(f,allow_pickle=False) as z:
            a=z['x'];b=z['y']
            assert a.shape==(len(b),64,24,12,3)
            ids=item['blank']
            assert np.all(b[ids]<0.)
            sources.append(a[ids])
            xs.append(a);ys.append(b)
            aux.append(z['aux'] if 'aux' in z else np.full((len(a),64,4),-9.,'f'))
    def gpu(v):return torch.from_numpy(np.concatenate(v)).to('cuda')
    blank=gpu(sources)
    data=initial=None
    if stage=='fin':
        data=(gpu(xs),gpu(ys),gpu(aux),sum(map(len,ys[:-1])))
        initial=fetch(f'resultado/pre{n}-0.npz')
        ref=json.loads(fetch(f'resultado/pre{n}.json').read_text())
        assert sha256(initial.read_bytes()).hexdigest()==ref['models'][0]['sha256']
    info=dict(task=n,phase=stage,batch=BATCH,backgrounds=len(blank),n=sum(map(len,ys)),
              torch=str(torch.__version__),cuda=str(torch.version.cuda),gpu=torch.cuda.get_device_name(0),models=[])
    for v in ([0] if stage=='pre' else [0,1,2]):
        seed=622001 if stage=='pre' else 622112+v
        t=time.monotonic()
        model,trace,generated=train(n,'cuda',seed,blank,data,initial,v)
        sync('cuda')
        duration=time.monotonic()-t
        f=tmp/f'{stage}{n}-{v}.npz'
        write_model(f,model)
        push(f)
        info['models'].append(dict(name=f.name,steps=trace[-1]['step'],seen=trace[-1]['step']*BATCH,
           generated=generated,seconds=duration,history=trace,seed=seed,peak=int(torch.cuda.max_memory_allocated()),
           sha256=sha256(f.read_bytes()).hexdigest(),diagnostic=diagnostic(model,'cuda')))
        del model
    f=tmp/f'{stage}{n}.json'
    f.write_text(json.dumps(info,allow_nan=False))
    push(f)
    print('completo',stage,n,flush=True)
if __name__=='__main__':
    if 'CLOUD_RUN_TASK_INDEX' in os.environ:cloud()
    else:raise SystemExit('El trabajador requiere un entorno de laboratorio. Para inferencia usa Laboratorio-62.command.')
