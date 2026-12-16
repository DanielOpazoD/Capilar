"""Diagnóstico de Fable en Selección. El cero final se compara con el real del simulador."""
from pathlib import Path
import json
import sys
import numpy as np
import torch
from banco30 import deficit
from datos31 import material
from predecir31 import previous
from evaluar31 import boot,ci


def apparent(r,end):
    target=.1+.9*end
    lo,hi=0.,r['cfg']['t90']
    for _ in range(40):
        m=(lo+hi)/2
        if deficit(m,r)>target:
            lo=m
        else:
            hi=m
    return (lo+hi)/2


def run(b):
    truth,ids,x=material(b,'elige30')
    p=previous(b,x)
    groups={}
    rows=[]
    for i,k in enumerate(ids):
        r=truth[k]
        if not p['gate'][i] or r['control']:
            continue
        with np.load(b/'elige30/cache'/(k+'.npz')) as f:
            t=f['t']+float(f['onset'])-r['onset']
        end=float(np.median([deficit(v,r) for v in t[t>=t[-1]-1.4]]))
        T=r['cfg']['t90']
        groups.setdefault(('elige30',r['group']),len(groups))
        rows.append((groups['elige30',r['group']],T,end,apparent(r,end)-T,p['old'][i]-T))
    g,t,end,a,e=np.array(rows).T
    W=np.vstack([np.ones(len(t)),boot(list(groups),31403)[:,g.astype(int)]])
    design=np.column_stack([np.ones_like(t),t,a])
    cross=np.column_stack([design[:,j]*design[:,k] for j in range(3) for k in range(3)])
    normal=(W@cross).reshape(-1,3,3)
    rhs=(W@(design*e[:,None]))[:,:,None]
    coef=np.linalg.solve(normal,rhs)[:,2,0]
    result=dict(n=len(t),families=len(groups),slope=float(coef[0]),ci=ci(coef[1:]))
    for name,keep in [('all',t>0),('slow',t>=6.),('long',t>=8.)]:
        result[name]=dict(n=int(keep.sum()),residual=float(end[keep].mean()),
                          apparentBias=float(a[keep].mean()),actualBias=float(e[keep].mean()))
    return result


if __name__=='__main__':
    torch.set_num_threads(2)
    result=run(Path(sys.argv[1]))
    Path(sys.argv[2]).write_text(json.dumps(result,allow_nan=False,indent=2)+'\n')
    print(result)
