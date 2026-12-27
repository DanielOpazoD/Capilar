"""Mismos segundos y geometría, dos realizaciones del sensor. Solo formación."""
import json
import numpy as np
import torch
from formar34 import collect,prepare,learn,TRAIN
from rejilla34 import inputs,source,ROOT
from red34 import SEEDS


def manifest(bank):
    return {r['key']:r for r in map(json.loads,(source(bank)/'truth.jsonl').read_text().splitlines())}


def paired():
    x,t,curve,_=collect()
    assert TRAIN[-1]=='aula'
    keys,_,_=inputs('aula')
    keymap={k:len(t)-len(keys)+i for i,k in enumerate(keys)}
    twins,hashes,maps=inputs('gemelos')
    orig=manifest('aula')
    alt=manifest('gemelos')
    left=[]
    right=[]
    for j,(k,h) in enumerate(zip(twins,hashes,strict=True)):
        row=alt[k]
        a=row['twin']
        before=orig[a]
        if row['sha256']!=h or row['noise']==before['noise']:
            raise ValueError('Gemelo sin verificar')
        def signature(r):
            return {k:v for k,v in r.items() if k not in ('sha256','key','noise','twin')}
        if signature(row)!=signature(before):
            raise ValueError('Se alteró la física del gemelo')
        if a in keymap:
            left.append(keymap[a])
            right.append(j)
    assert len(set(left))==len(left)>0 and np.all(t[left]>0)
    links=np.column_stack([left,np.arange(len(left))+len(t)])
    print('Pares de formación',len(left),flush=True)
    return (np.concatenate([x,maps[right]]),np.r_[t,t[left]],np.vstack([curve,curve[left]]),links),len(t)


if __name__=='__main__':
    torch.set_num_threads(3)
    device='mps' if torch.backends.mps.is_available() else 'cpu'
    data,n=paired()
    batch=prepare(data,'mapa',device)
    del data
    for seed in SEEDS:
        learn('estable',seed,batch,device,ordinary=n)
