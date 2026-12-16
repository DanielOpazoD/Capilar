"""Relectura descriptiva con el reloj de gemelos. No utilizar para selección."""
import csv
import json
import numpy as np
import torch
from datos34 import ROOT,save
from evaluar34 import BANKS,report,change
from red34 import infer
from rejilla34 import inputs


def post(name):
    with (ROOT/(name+'.csv')).open(encoding='utf-8-sig') as f:
        rows=list(csv.DictReader(f))
    result={}
    for bank in BANKS[name]:
        idx={r['key']:r for r in rows if r['bank']==bank and r['total'] and r['rep']=='False'}
        if not idx:
            continue
        keys,hashes,x=inputs(bank)
        sel=np.isin(keys,list(idx))
        assert set(keys[sel])==set(idx)
        v=infer(x[sel],'estable')[:,:,0].mean(1)
        for key,h,y in zip(keys[sel],hashes[sel],v,strict=True):
            assert idx[key]['digest']==h
            idx[key]['estable']=float(y)
    data=[dict(bank=r['bank'],group=r['group'],T=float(r['T']),
               **{k:float(r[k]) for k in ['referencia','base','total','estable'] if r.get(k)})
          for r in rows if r['rep']=='False']
    result={k:report(data,k) for k in ('referencia','base','total','estable')}
    result['cambio']=change(data,'total','estable')
    assert result['total']['fp']==result['estable']['fp']
    return result


if __name__=='__main__':
    torch.set_num_threads(2)
    out={}
    for name in BANKS:
        out[name]=post(name)
        s=out[name]['estable']
        print(name,s['hits'],s['mae'],s['fp'],flush=True)
    save(ROOT/'posterior.json',out)
