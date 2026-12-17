"""Ajuste pareado en MP4. No recibe ninguna escena de calibración ni de evaluación."""
import json,time,os
from hashlib import sha256
from pathlib import Path
import numpy as np
import torch
from gemelos61 import engine,rank,pair

def adapt(x,y,matching,background,fraction):
    def sample(batch,device):
        n=batch//2
        k=int(n*fraction)
        p=torch.randint(len(matching),(n-k,),device=device)
        i,j=matching[p].unbind(1)
        f=x[i].float()
        g=x[j].float()
        goal=y[i]
        if k:
            a,b=pair(background,k*2)
            f=torch.cat((f,a[:k]))
            g=torch.cat((g,a[k:]))
            goal=torch.cat((goal,b[:k]))
        # Una misma perturbación a los dos miembros. El signo de la perturbación no predice el resultado.
        flip=torch.rand((n,1,1,1,1),device=device)<.5
        gain=.87+.26*torch.rand((n,1,1,1,1),device=device)
        gain=gain*(.965+.07*torch.rand((n,1,1,1,3),device=device))
        delta=torch.randn_like(f)*torch.rand((n,1,1,1,1),device=device)
        def perturb(a):
            return (torch.where(flip,a.flip(3),a)*gain+delta).clamp(0.,255.)
        return torch.cat((perturb(f),perturb(g))),torch.cat((goal,-torch.ones_like(goal)))
    return sample

def cloud():
    from google.cloud import storage
    assert torch.cuda.is_available()
    torch.set_float32_matmul_precision('high')
    torch.set_num_threads(1)
    n=int(os.environ['CLOUD_RUN_TASK_INDEX'])
    assert 0<=n<3
    bucket=storage.Client(project=os.environ['PILOTO_PROYECTO']).bucket(os.environ['PILOTO_SALIDA'])
    tmp=Path('/tmp')
    def fetch(name):
        p=tmp/Path(name).name
        bucket.blob(name).download_to_filename(str(p))
        return p
    def send(p):
        bucket.blob('resultado/'+p.name).upload_from_filename(str(p),if_generation_match=0)
    folder=Path(__file__).parent
    docs=json.loads((folder/'parejas.json').read_text())
    manifest=json.loads((folder/'datos.json').read_text())
    xs=[];ys=[]
    for i,digest in enumerate(manifest):
        f=fetch(f'datos/entrena{i}.gpu.npz')
        assert sha256(f.read_bytes()).hexdigest()==digest
        with np.load(f,allow_pickle=False) as z:
            xs.append(z['x']);ys.append(z['y'])
    x,y=(torch.from_numpy(np.concatenate(z)).to('cuda') for z in (xs,ys))
    matching=torch.tensor(docs['indices'],device='cuda')
    assert (y[matching[:,0]]>0).all() and (y[matching[:,1]]<0).all()
    back=x[torch.tensor(docs['null'],device='cuda')]
    p=fetch(f'resultado/par{n}-0.npz')
    assert sha256(p.read_bytes()).hexdigest()==docs['par'][n]
    engine.objective=rank
    print('inicio duo',n,len(matching),len(back),flush=True)
    info=dict(task=n,phase='duo',gpu=torch.cuda.get_device_name(0),torch=str(torch.__version__),
              n=len(y),pairs=len(matching),backgrounds=len(back),batch=engine.BATCH,models=[])
    for j,(fraction,steps) in enumerate([(.0,1800),(.625,6144)]):
        engine.make=adapt(x,y,matching,back,fraction)
        seed=61940+10*j+n
        tick=time.monotonic()
        net,history=engine.train(n,'cuda',seed,0,steps,initial=p)
        engine.sync('cuda')
        elapsed=time.monotonic()-tick
        f=tmp/f'duo{n}-{j}.npz'
        engine.save(f,net)
        send(f)
        info['models'].append(dict(name=f.name,seed=seed,steps=steps,seen=steps*engine.BATCH,
                 synthetic=fraction,seconds=elapsed,peak=int(torch.cuda.max_memory_allocated()),
                 sha256=sha256(f.read_bytes()).hexdigest(),history=history))
    f=tmp/f'duo{n}.json'
    f.write_text(json.dumps(info))
    send(f)
    print('completo duo',n,flush=True)

if __name__=='__main__':cloud()
