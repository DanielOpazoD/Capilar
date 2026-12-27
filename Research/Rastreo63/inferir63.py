"""Lectura ciega del campo BGR y reproducción de 62 con consenso sobre los mismos píxeles."""
from pathlib import Path
import json,sys,torch
import numpy as np
from hashlib import sha256
from modelo63 import Tracker
from trabajo63 import load
from inferir62 import (old,summary,prior,weights,forward,guard,inherit,fields,digest,save)
from combinar62 import check,agree
from confirmar62 import arm
from reposo62 import vet
from decision62 import apply,estimate

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]/'build/r63'
OUT=HERE.parents[2]/'outputs/Capilar-63'

def paths(stage='fin'):
    return [ROOT/'gpu'/f'{stage}{k}-{j}.npz' for k in range(3) for j in range(3 if stage=='fin' else 1)]

@torch.inference_mode()
def predict(z,models=None,device='cpu',condition='normal',batch=32):
    assert z.ndim==5 and z.shape[1:]==(64,32,24,3) and z.dtype==np.uint8
    assert condition in ('normal','fijo','sinMascara')
    maps={};pred=[];curve=[];pose=[]
    models=models or paths()
    for path in models:
        net=load(Tracker(int(path.stem[3])),path).to(device).eval()
        p=[];d=[];r=[]
        for j in range(0,len(z),batch):
            a=torch.as_tensor(z[j:j+batch],device=device)
            o=net(a,static=condition=='fijo',unmasked=condition=='sinMascara')
            p.append((o['time'].softmax(-1)*o['event'].sigmoid()[:,None]).cpu().numpy())
            d.append(o['curve'].cpu().numpy())
            r.append((o['pose']*.1).cpu().numpy())
            if condition=='normal':
                for k,v in [('flow',o['flow']),('sq',o['flow'].square()),('spec',o['spec']),('valid',o['valid'].sigmoid())]:
                    if k not in maps:maps[k]=np.zeros((len(z),*v.shape[1:]),'f')
                    maps[k][j:j+len(a)]+=v.cpu().numpy()/len(models)
        pred.append(np.concatenate(p));curve.append(np.concatenate(d));pose.append(np.concatenate(r))
        del net
    if maps:
        maps['sigma']=np.sqrt(np.maximum(0.,maps.pop('sq')-maps['flow']**2).sum(-1))
    result=dict(maps,p=np.stack(pred),d=np.stack(curve),r=np.stack(pose))
    if not all(np.isfinite(v).all() for v in result.values()):raise ValueError('Predicción no finita.')
    return result

def read(name,verify=False):
    rows=json.loads((ROOT/f'{name}.json').read_text())
    with np.load(ROOT/f'{name}.npz',allow_pickle=False) as f:z=dict(f)
    assert np.array_equal(z['index'],[i for i,r in enumerate(rows) if r['reason']=='ok'])
    if verify:assert all(digest(ROOT/name/'clips'/(r['key']+'.mp4'))==r['sha'] for r in rows)
    return rows,z

def legacy(z,device):
    return dict(early=prior(z['x'],device),**forward(z['x'],weights(),device))

def baseline(rows,z,raw):
    a=summary(raw['early'])
    b=estimate(fields(raw,arm()['family']))
    g=vet(z)
    level61=inherit(rows,z,guard(z),raw['early'])
    out=apply(rows,z,[r['base'] for r in rows],b,g,arm())
    ok=agree(a,b,g)
    for j,i in enumerate(z['index']):
        if out[i] is None and level61[i] and ok[j]:
            out[i]=dict(level61[i],t90=float(.5*(a['estimate'][j]+b['estimate'][j])))
            assert 0<out[i]['t90']<=out[i]['at']-out[i]['onset']<=10.
    return out,a,b

def cache(name,stage,device=None):
    import time
    t=time.monotonic()
    file=ROOT/f'{stage}-{name}.npz'
    device=device or old.DEVICE
    if stage=='legacy':check()
    source=ROOT/f'{name}.npz'
    with np.load(source,allow_pickle=False) as f:
        if stage=='legacy':out=legacy({'x':f['x']},device)
        else:out=predict(f['z'],paths(stage if stage in ('pre','rev') else 'fin'),device,
                         stage if stage in ('fijo','sinMascara') else 'normal')
    np.savez(file,**out)
    print(stage,name,device,round(time.monotonic()-t,2),flush=True)

def cached(name,stage):
    with np.load(ROOT/f'{stage}-{name}.npz',allow_pickle=False) as f:return dict(f)

if __name__=='__main__':
    torch.set_num_threads(2)
    for name in sys.argv[2:]:cache(name,sys.argv[1])
