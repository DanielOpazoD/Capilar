"""Lectores temporales de una sola secuencia, entrenados con escenas completas."""
from pathlib import Path
import sys
import numpy as np
import torch
from torch.nn import functional as F

from banco29 import SETS
from evaluar26 import read
from entrenar26 import targets
from red26 import Crossing,TIMES,sample,integrate,load

# Las curvas de los exámenes de 28 no forman parte del aprendizaje.
TRAIN27={'examen':2100,'interferencia':576,'umbral':432,'visibilidad':720,'reto':720}
TRAIN28={'aprende':1800,'destellos':864}
LINEAR=np.linspace(.20,11.6,96,dtype='f')
VIEWS=('x','prior','plain')
KINDS=('base','pares','masa')


def path(root,s,view):
    return (root/'rgb' if view=='prior' else root)/(s+'.npz')


def samples(g,h,view):
    arrays=[]
    times=[]
    shapes=[]
    group={}
    sources=[(h.parent/'r27',TRAIN27),(h,TRAIN28),(g,{'ritmos':SETS['ritmos'][1]*SETS['ritmos'][2]})]
    for root,counts in sources:
        for s,n in counts.items():
            rows=read(root/s/'truth.jsonl',n)
            with np.load(path(root,s,view)) as d:
                x=d['plain' if view=='plain' else 'x']
                keys=d['keys'].tolist()
                if len(keys)!=len(set(keys)) or not np.isfinite(x).all():
                    raise ValueError('Serie inválida')
                keep=[]
                for i,(k,sha) in enumerate(zip(keys,d['hashes'],strict=True)):
                    r=rows[k]
                    if sha!=r['hash']:
                        raise ValueError('Se mezclaron los archivos de desarrollo')
                    if r['control']:
                        continue
                    keep.append(i)
                    group.setdefault((s,r['group']),[]).append(len(times))
                    times.append(r['cfg']['t90'])
                    shapes.append(r['cfg']['shape'])
                arrays.append(x[keep])
    return (torch.from_numpy(np.concatenate(arrays)),torch.tensor(times),torch.tensor(shapes),
            list(group.values()))


def paired_error(pred,target,index,count):
    # Restar el error medio de cada familia conserva las diferencias de
    # tiempo verdaderas. Forzar igualdad borraría la intervención temporal.
    e=pred-target
    center=torch.zeros_like(count,dtype=e.dtype).index_add_(0,index,e)/count
    return F.smooth_l1_loss(e,center[index],beta=.4)


def fit(g,h,kind,view,seed,epochs=None):
    if kind not in KINDS or view not in VIEWS:
        raise ValueError('Lector desconocido')
    torch.set_num_threads(2)
    torch.manual_seed(seed+200)
    rng=np.random.default_rng(seed+200)
    x,y,shape,members=samples(g,h,view)
    linear=kind=='masa'
    steps=epochs or (34 if linear else 22)
    axis=torch.tensor(LINEAR if linear else TIMES)
    if linear:
        model=Crossing(x.shape[-1])
        norm=torch.sqrt(x.square().mean((0,1))+.000016)
    else:
        model,norm=load(h.parent/'r27'/f'{view}-{seed}.pt')
    opt=torch.optim.AdamW(model.parameters(),lr=.0026 if linear else .00075,weight_decay=.01)
    scheduler=torch.optim.lr_scheduler.CosineAnnealingLR(opt,steps,eta_min=.00007)
    print(kind,view,seed,x.shape,len(members),flush=True)
    for epoch in range(steps):
        logs=[]
        for ids in np.array_split(rng.permutation(len(members)),44):
            groups=[members[j] for j in ids]
            index=torch.tensor(sum(groups,[]))
            count=torch.tensor(list(map(len,groups)))
            group=torch.repeat_interleave(torch.arange(len(ids)),count)
            scale=torch.tensor(rng.uniform(.86,1.16,len(ids)),dtype=torch.float32)[group]
            signal=(sample(x[index],axis,scale)/norm).clamp(-5.,5.)
            signal=signal*(1.+.05*torch.randn_like(signal[:,:1]))+.009*torch.randn_like(signal)
            duration=y[index]*scale
            out=model(signal)
            ref=targets(axis,duration,shape[index])
            if linear:
                # Una sola distribución ordenada. Su acumulada nunca retrocede.
                logits=out[:,:,0]
                prob=logits.softmax(1)
                pred=prob@axis
                keep=1.-prob.cumsum(1)+.5*prob
                density=torch.softmax(-.5*((axis[None]-duration[:,None])/.24)**2,dim=1)
                curve=(keep-ref[:,:,0]).square().mean()
                loss=(.20*F.cross_entropy(logits,density)+3.*curve
                      +F.binary_cross_entropy_with_logits(out[:,:,1],ref[:,:,1]))
            else:
                pred=integrate(out,axis)
                loss=2*F.binary_cross_entropy_with_logits(out,ref)
            loss=loss+F.smooth_l1_loss(pred,duration,beta=.31)
            if kind!='base':
                loss=loss+.46*paired_error(pred,duration,group,count)
            opt.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(),2.)
            opt.step()
            logs.append(float((pred.detach()-duration).abs().mean()))
        scheduler.step()
        if epoch%5==0 or epoch+1==steps:
            print(epoch+1,round(float(np.mean(logs)),4),flush=True)
    with (g/f'{kind}-{view}-{seed}.pt').open('xb') as f:
        torch.save(dict(net=model.state_dict(),rms=norm,kind=kind,view=view,seed=seed),f)


if __name__=='__main__':
    fit(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3],sys.argv[4],int(sys.argv[5]))
