"""Unión por clave y SHA-256. Solo se importa desde el laboratorio."""
import json
from collections import defaultdict
import numpy as np
from campos35 import ROOT,SETS,source
from predecir35 import predictions
from datos33 import save,report,quantile,finite


def manifest(bank):
    a=list(map(json.loads,(source(bank)/'truth.jsonl').read_text().splitlines()))
    truth={r['key']:r for r in a}
    if bank in SETS:
        from simular35 import design
        start,n=SETS[bank]
        expected={r['key'] for s in range(start,start+n) for r in design(s,bank)}
        if len(truth)!=len(a) or set(truth)!=expected:
            raise ValueError('Manifiesto incompleto')
    return truth


def rows(bank):
    truth=manifest(bank)
    with np.load(ROOT/'series'/(bank+'.npz')) as f:
        keys,h,why=(f[k] for k in ('keys','hashes','reasons'))
    if set(keys)!=set(truth) or len(keys)!=len(truth):
        raise ValueError('Claves faltantes')
    out=[]
    for key,d,w in zip(keys,h,why,strict=True):
        r=truth[key]
        if r['sha256']!=d:
            raise ValueError('Hash incompatible')
        out.append(dict(bank=bank,key=str(key),group=r['seed'],kind=r['kind'],T=r['T'] or 0.,
                        rep=r['replica'],reason=str(w),digest=str(d),glove=r['glove'],target=r['target'],
                        n=r['n'],neighbor=r['neighbor'],sweep=r['sweep'],orbit=r['orbit'],
                        width=r['width'],start=r['start'],knot=r['knot']))
    return out


def gather(bank):
    all_rows=rows(bank)
    use=[r for r in all_rows if not r['reason']]
    with np.load(ROOT/'base'/(bank+'.npz')) as f:
        q=dict(f)
    keys=q.pop('keys')
    h=q.pop('hashes')
    if not np.array_equal(keys,[r['key'] for r in use]) or not np.array_equal(h,[r['digest'] for r in use]):
        raise ValueError('Referencia desalineada')
    y=predictions(bank,keys,h)
    for i,r in enumerate(use):
        r['obs']={k:v[i] for k,v in {**q,**y}.items()}
    return all_rows


def join(use):
    return {k:np.asarray([r['obs'][k] for r in use]) for k in use[0]['obs']}


def pairs(rows,kind):
    groups=defaultdict(dict)
    for r in rows:
        groups[r['bank'],r['group']][r['kind']]=r
    choose={'adyacentes':[('a','b'),('b','c')],'extremos':[('a','c')],
            'independiente':[('a','ruido'),('ruido','c')],'reflejo':[('sinFoco','b')],
            'ruido':[('b','ruido')]}[kind]
    return [(g[a],g[b]) for g in groups.values() for a,b in choose if a in g and b in g]
