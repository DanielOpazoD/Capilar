"""Pronósticos de desarrollo, sin abrir ninguno de los dos bancos de evaluación."""
import json,sys
import numpy as np
import torch
from collections import Counter
from banco52 import ROOT,save
from modelos52 import all_outputs
from datos52 import retrieve
from secuencia52 import neural
from entrenar52 import labels

def sense(batch,net=True):
    full = all_outputs(batch)
    if net and full:
        for i in range(0,len(full),64):
            part = {k:t[i:i+64] for k,t in batch.items()}
            for u,p in zip(full[i:i+64],neural(part),strict=True):
                u.update(p)
    return full

def attach(rows,out):
    for r in rows:
        packet = r['reader']
        packet['calls'] = [dict(out[j],**prev) for j,prev in zip(packet['ix'],packet['probes'],strict=True)]

def develop(name,network):
    assert name in ('control','piloto')
    rows,b = retrieve(name)
    state,valid,goal = labels(rows,b)
    z = sense(b,network)
    attach(rows,z)
    key = name if network else name+'-arboles'
    save(ROOT/(key+'-prueba.json'),rows)
    print(name,len(rows),Counter(p['reader']['reason'] for p in rows if p['T']))
    for k in range(5):
        a = [v for j,v in enumerate(z) if state[j]==k]
        if a:
            print(k,len(a),'media',np.round(np.mean([v['state'] for v in a],0),3),
                    np.round(np.mean([v['seq'] for v in a],0),3) if network else '')
    for mode in ('normal','retoma'):
        a = [r for r in rows if r['group']==mode and r['reader']['e51'] and r['reader']['calls'] and r['T']]
        print(mode,len(a),'visitas 2',sum(len(r['reader']['calls'])==2 for r in a))
        if not a:
            continue
        for j in (0,-1):
            keys = ['net','raw','continuous','resume','local','clock']+(['age'] if network else [])
            err = np.array([[r['reader']['e51']['t90']]+[r['reader']['calls'][j][k] for k in keys] for r in a])-np.array([r['T'] for r in a])[:,None]
            print(j,'MAE',np.round(abs(err).mean(0),3),'aciertos',(abs(err)<.5).sum(0),flush=True)

if __name__=='__main__':
    torch.set_num_threads(1)
    for name in ('control','piloto'):
        develop(name,'--arboles' not in sys.argv)
