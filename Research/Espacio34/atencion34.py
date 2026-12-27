"""Comparar los pesos aprendidos con la huella real. Exclusivamente tras la inferencia."""
from collections import defaultdict
import csv
import json
import numpy as np
import torch
from datos34 import ROOT,save
from rejilla34 import inputs
from red34 import infer
from auditar34 import geometry,check


def measure(bank='prueba'):
    keys,_,x=inputs(bank)
    with (ROOT/'principal.csv').open(encoding='utf-8-sig') as f:
        chosen={r['key'] for r in csv.DictReader(f) if r['bank']==bank and r['rep']=='False'
                and float(r['T'])>0 and r['total']}
    use=np.isin(keys,list(chosen))
    keys=keys[use]
    x=x[use]
    assert set(keys)==chosen
    idx={k:i for i,k in enumerate(keys)}
    physical=x[0,:,-1]
    att={'uniforme':np.full((len(keys),len(physical),25),.04)}
    for arm in ['fijo','mapa']:
        _,p=infer(x,arm,attention=True)
        att[arm]=p.mean(-1)
    groups=defaultdict(list)
    for r in map(json.loads,(ROOT/bank/'truth.jsonl').read_text().splitlines()):
        if r['key'] in chosen:
            groups[r['seed']].append(r)
    counts=0
    results=defaultdict(list)
    for rows in groups.values():
        s=geometry(rows[0])
        for r in rows:
            i=idx[r['key']]
            t,cells=check(r,s,bank,spatial=True)
            nearest=abs(t[None]-physical[:,None]).argmin(1)
            visible=(x[i,:,-2]>0)&(physical>=t[0])&(physical<=t[-1])&(abs(t[nearest]-physical)<.12)
            assert visible.any()
            counts+=int(visible.sum())
            # Media de las dos rejillas de observación con el mismo peso espacial.
            zones=cells[nearest[visible]].mean(1)
            for k,w in att.items():
                z=(w[i,visible,:,None]*zones).sum(1)
                results[k].append(np.r_[z.mean(0),z[:,1].min(),z[:,2].max()])
    out=dict(n=len(chosen),instants=counts)
    for k,data in results.items():
        a=np.stack(data)
        out[k]=dict(target=float(a[:,0].mean()),high=float(a[:,1].mean()),
                    neighbor=float(a[:,2].mean()),everBelowHalf=int((a[:,3]<.5).sum()),
                    everNeighbor5=int((a[:,4]>.05).sum()))
    return out


if __name__=='__main__':
    torch.set_num_threads(2)
    data=measure()
    save(ROOT/'atencion.json',data)
    print(data)
