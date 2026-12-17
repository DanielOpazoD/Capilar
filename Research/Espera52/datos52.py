"""Construir la secuencia de oportunidades. Nunca condicionar la primera a que exista la segunda."""
import json,sys,os
import numpy as np
import torch
from banco52 import ROOT,BANK,save,verify
from preparar52 import cases,read
from senal52 import visit,EPS
from curvas51 import context
from datos51 import group
from candidato51 import dispatch
from combinaciones51 import infer

def vector(v,e,d):
    if e and abs(v['at']-e['at'])<EPS:
        ctx = context(e)
    else:
        ctx = np.zeros(8,dtype='f')
    # Los modelos solo reciben observaciones, no el estado final ni la identidad de la toma.
    m = v['mat']
    move = np.linalg.norm(np.diff(m[:,:2],axis=0),axis=1)/d['radius']
    t = v['stamps']
    speed = move/np.maximum(.05,np.diff(t))
    q = [d['spread'],d['votes'],np.linalg.norm(d['shift'])/d['radius'],
       np.ptp(m[:,2]),np.ptp(m[:,3]),np.median(m[:,4]),np.median(speed),np.percentile(speed,90),
       np.max(np.diff(t)),t[0]-v['onset'],v['at']-t[-1]]
    return dict(x=v['x'][None],g=v['g'][None],u=v['u'][None],has=bool(v['has']),dense=v['dense'],
            at=float(v['at']),onset=float(v['onset']),info=ctx,q=np.array(q,dtype='f'))

def observations(meta,d):
    e = meta['e']
    return [vector(v,e,d) for suffix in ('a','b') if (v:=visit(d,suffix))]

def old(meta,sensor,anchor):
    return dispatch(meta['e'],meta['h'],sensor,meta['m'],anchor)[0]

def prior_inputs(meta,d):
    center = (d['base']+d['shift']).tolist() if 'base' in d else None
    return observations(meta,d),center

def blocks(batch):
    n = len(batch['at'])
    result = []
    for i in range(0,n,128):
        result += infer({k:v[i:i+128] for k,v in batch.items()},0)
    return result

def arrange(jobs):
    packets,readings = [],[]
    for r in jobs:
        meta,d = read(r)
        obs,anchor = prior_inputs(meta,d)
        ix = list(range(len(readings),len(readings)+len(obs)))
        readings.extend(obs)
        packets.append(dict(meta,anchor=anchor,ix=ix))
    batch = group(readings) if readings else None
    previous = blocks(batch) if readings else []
    for packet in packets:
        packet['probes'] = [previous[i] for i in packet['ix']]
        packet['e51'] = old(packet,packet['probes'][0] if packet['ix'] else None,packet['anchor'])
    return packets,batch

def build(name):
    verify()
    rows = [r for folder,r in cases(name)]
    assert len(set(r['key'] for r in rows))==len(rows)
    if name=='curso':
        assert not {r['seed'] for r in rows}&{r['seed'] for _,r in cases('control')}
    packets,batch = arrange(rows)
    np.savez(ROOT/(name+'-entradas.npz'),**batch)
    save(ROOT/(name+'-datos.json'),[dict(r,reader=p) for r,p in zip(rows,packets,strict=True)])
    print(name,len(set(r['seed'] for r in rows)),len(rows),sum(len(p['ix'])>0 for p in packets),
        len(batch['at']),sum(bool(p['e51']) for p in packets),flush=True)

def retrieve(name):
    with np.load(ROOT/(name+'-entradas.npz'),allow_pickle=False) as a:
        batch = dict(a)
    return json.loads((ROOT/(name+'-datos.json')).read_text()),batch

if __name__=='__main__':
    torch.set_num_threads(1)
    for name in sys.argv[1:]:
        if name not in ('curso','control','piloto'):
            raise ValueError('Lanzar examen52 con el modelo sellado')
        build(name)
