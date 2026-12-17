"""Aprender el residuo óptico sobre parejas de entrenamiento, sin etiquetas T90."""
from collections import defaultdict
import time,sys
import torch
import numpy as np
from base49 import ROOT,records
from cache49 import BANKS
from luz49 import Light,transform,export,network,restore

def data(name):
    lookup = {r['key']:dict(r,source=f.name) for f,r in records(BANKS[name])}
    with np.load(ROOT/(name+'-luz.npz'),allow_pickle=False) as c:
        return {k:c[k] for k in c if k!='keys'},[lookup[k] for k in c['keys']]

def pairs(rows):
    # La escena sin reflejo es una etiqueta de entrenamiento y jamás una entrada del lector.
    group = defaultdict(dict)
    for i,r in enumerate(rows):
        s = r['seed']
        if r['source'] in ('mapa','factor','factor2','replica-factor'):
            group[s,r['group']][r['spec']] = i
        elif r['source'] in ('curso','espacio') and r['variant'] in ('directo','luz'):
            group[s,'normal'][r['variant']=='luz'] = i
        elif r['source'] in ('piloto','sensor') and r['variant'] in ('base','brillo','camara','ambos'):
            group[s,r['auto']][r['spec']] = i
    return np.array([(g[False],g[True]) for g in group.values() if len(g)==2],dtype=int)

def fit(x,rows,seed=4907,epochs=30):
    torch.manual_seed(seed)
    a,b = pairs(rows).T
    assert all(rows[i]['T']==rows[j]['T'] and rows[i]['seed']==rows[j]['seed'] for i,j in zip(a,b,strict=True))
    train = np.r_[b,a]
    clean = np.r_[a,a]
    mu = x[train].mean((0,1))
    scale = x[train].std((0,1)).clip(.01)
    u = transform(x[train],mu,scale)
    y = torch.tensor((x[train,:,0]-x[clean,:,0])/5.)
    model = Light(x.shape[2])
    opt = torch.optim.AdamW(model.parameters(),lr=.003,weight_decay=.016)
    for epoch in range(epochs):
        if epoch==epochs*3//4:
            opt.param_groups[0]['lr'] *= .25
        for ids in torch.randperm(len(train)).split(96):
            v = model(u[ids])
            err = v-y[ids]
            loss = torch.mean(torch.sqrt(err.square()+.018))
            loss += .12*torch.mean(torch.abs(torch.diff(v,dim=1)))
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
    return export(model,mu,scale)

def inspect(x,rows,m):
    i,j = pairs(rows).T
    v = restore(x,network(m),m)
    raw = x[:,:,0]-np.median(x[:,-4:,0],1,keepdims=True)
    err = lambda a,b:round(float(np.mean(np.abs(a-b))),3)
    print('pares',len(i),'bruto',err(raw[i],raw[j]),'corregido',err(raw[i],v[j]),
           'ambos',err(v[i],v[j]),'coste sin brillo',err(raw[i],v[i]),flush=True)

if __name__=='__main__':
    torch.set_num_threads(1)
    time0 = time.monotonic()
    a,rows = data('ajuste')
    m = fit(a['x'],rows)
    np.savez(ROOT/'luz.npz',**m)
    print('segundos',time.monotonic()-time0,flush=True)
    for name in ('ajuste','desarrollo'):
        x,r = data(name)
        print(name,flush=True)
        inspect(x['x'],r,m)
