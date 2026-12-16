"""Separar el ensayo de continuidad de las lecturas del reloj con admisión anterior."""
import sys
import numpy as np
import torch
from rejilla34 import ROOT,storage,grid
from series33 import baseline,one
from referencia34 import fixed
from inferir33 import predictions
from confianza34 import optical
from red34 import ARMS,infer
from contorno34 import ALLOWED


def run(bank):
    folder=ROOT/'amplio'/bank
    with np.load(storage(bank)/'series'/(bank+'.npz')) as f:
        allowed={k:d for k,d,w in zip(f['keys'],f['hashes'],f['reasons'],strict=True) if w in ALLOWED}
    paths=sorted(folder.glob('*.npz'))
    if {p.stem for p in paths}!=allowed.keys():
        raise ValueError('Procesamiento de contornos incompleto')
    keys=[]; grids=[]; clocks=[]
    for p in paths:
        with np.load(p) as f:
            if str(f['reason']):
                continue
            if str(f['digest'])!=allowed[p.stem]:
                raise ValueError('MP4 de seguimiento alterado')
            keys.append(p.stem)
            grids.append(grid(f))
        clocks.append(one(p)[3])
    out=ROOT/'adicional'
    out.mkdir(exist_ok=True)
    args={}
    if keys:
        features,raw,info=map(np.stack,zip(*clocks,strict=True))
        q=fixed(baseline(features),info,predictions(raw))
        g=np.stack(grids)
        x=np.stack([infer(g,k) for k in ARMS],1)
        args=dict(**q,net=x,rest=np.ones(len(keys),bool),admit=np.zeros(len(keys),bool),optics=optical(g))
    np.savez(out/(bank+'.npz'),keys=np.array(keys),**args)
    print(bank,'calculado',flush=True)


def attach(rows,bank):
    with np.load(ROOT/'adicional'/(bank+'.npz')) as f:
        d=dict(f)
    by={r['key']:r for r in rows if r['bank']==bank}
    keys=d.pop('keys')
    if not len(keys):
        return []
    from datos34 import check_time
    d['timing']=check_time(bank,keys,d['rest'])
    net=d.pop('net').astype(float)
    out=[]
    for i,k in enumerate(keys):
        row=by[k]
        if row['reason'] not in ALLOWED or 'q' in row:
            raise ValueError('Candidato duplicado')
        row.update(q={k:v[i] for k,v in d.items()},net=net[i],support=True,onset=float(d['info'][i,0]))
        out.append(row)
    return out


if __name__=='__main__':
    torch.set_num_threads(2)
    for name in sys.argv[1:]:
        run(name)
