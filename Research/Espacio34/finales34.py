"""Intercambiar el final observado en pares con prefijo común. Solo diagnóstico posterior."""
import json
import sys
import numpy as np
import torch
from red34 import infer
from rejilla34 import inputs,ROOT
from datos34 import metadata,save
from evaluar34 import pairs


def test(bank):
    rows=metadata(bank)
    keys,_,x=inputs(bank)
    with np.load(ROOT/'referencia'/(bank+'.npz')) as q:
        assert np.array_equal(keys,q['keys'])
        idx={k:i for i,k in enumerate(keys) if q['admit'][i]}
    report={}
    for kind in (['corto'] if bank=='lento' else ['amplio','fino']):
        p=[(a,b) for a,b in pairs(rows,kind) if a['key'] in idx and b['key'] in idx]
        # El final puede intercambiarse solo en este ensayo de sensibilidad.
        # Ni el nudo ni la clave del compañero entran al lector por archivo.
        a,b=[np.stack([x[idx[r[i]['key']]] for r in p]) for i in (0,1)]
        delta=np.array([s['T']-r['T'] for r,s in p])
        knot=np.array([r['knot'] for r,s in p])
        t=a[0,:,-1]
        def sub(q):
            return float(delta@q/(delta@delta))
        def freeze(g):
            out=g.copy()
            for i,k in enumerate(knot):
                cut=np.searchsorted(t,k-.35)
                out[i,cut:,:261]=g[i,cut-2:cut,:261].mean(0)
            return out
        def exchange(g,h):
            out=g.copy()
            for i,k in enumerate(knot):
                cut=np.searchsorted(t,k+.15)
                out[i,cut:,:261]=h[i,cut:,:261]
            return out
        def permute(g):
            # La misma permutación se conserva a través del tiempo y de ambos miembros.
            h=g.copy()
            v=h[:,:,:150].reshape(len(h),len(t),2,25,3)
            for i in range(len(g)):
                order=np.random.default_rng(34100+i).permutation(25)
                v[i]=np.take(v[i],order,axis=2)
            return h
        def contrast(g):
            z=g[:,:,:261].reshape(len(g),len(t),87,3)
            value=z[:,:,:,1]-z[:,:,:,0]
            return value[:,:,:25].mean(2)-np.median(value[:,:,50:68],2)
        q=contrast(b)-contrast(a)
        red=np.array([v[(t>=k+1.)&(t<12.)].mean() for v,k in zip(q,knot,strict=True)])
        result=dict(n=len(p),meanDifference=float(delta.mean()),crossColorOrder=int(sum(red>0)))
        for method in ('fijo','mapa'):
            net={}
            for label,A,B in [('observada',a,b),('congelada',freeze(a),freeze(b)),
                              ('intercambiada',exchange(a,b),exchange(b,a)),('permutada',permute(a),permute(b))]:
                y=infer(np.concatenate([A,B]),method)[:,: ,0].mean(1)
                d=y[len(p):]-y[:len(p)]
                net[label]=dict(slope=sub(d),order=int(sum(d>0)),mean=float(d.mean()))
            result[method]=net
        report[kind]=result
        print(bank,kind,len(p),result['mapa'],flush=True)
    save(ROOT/('colas-'+bank+'.json'),report)


if __name__=='__main__':
    torch.set_num_threads(2)
    for bank in sys.argv[1:]:
        test(bank)
