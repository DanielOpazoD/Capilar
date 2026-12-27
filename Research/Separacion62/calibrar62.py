"""Ajuste sin acceso a los tres exámenes. Congelar antes de ejecutar evaluar62.py."""
from inferir62 import (old,read_bank,ROOT,HERE,forward,weights,ensure61,guard,prior,inherit,fields,GROUPS,
                       signature,digest,save)
from decision62 import accept,estimate,apply
from evaluar61 import joint,passes
from elegido60 import tag
import numpy as np
import sys,torch

def data(name,cache=False):
    assert name in ('ajuste','control','seguridad','frontera')
    if name=='seguridad':
        rows,z=old.read_bank(name)
        assert len(rows)==640 and {r['seed'] for r in rows}==set(range(1716001,1716321))
    else:
        rows,z=read_bank(name)
        first,count=dict(ajuste=(1812001,80),control=(1813001,200),frontera=(1818001,240))[name]
        assert {r['seed'] for r in rows}==set(range(first,first+count))
    if name!='ajuste':assert all(r['T'] is None for r in rows)
    path=ROOT/f'cache-12-{name}.npz'
    if not cache:
        np.savez(path,**forward(z['x'],weights(),old.DEVICE))
    with np.load(path,allow_pickle=False) as f:x=dict(f)
    assert x['p'].shape==(12,len(z['index']),100)
    return rows,z,guard(z),x

def baseline(rows,out):
    return [dict(r,base=e) for r,e in zip(rows,out,strict=True)]

def perf(rows,z,m,g,policy):
    out=apply(rows,z,[r['base'] for r in rows],m,g,policy)
    slow=[i for i,r in enumerate(rows) if (r['T'] or 0.)>=6.]
    a=joint(rows,out)
    b=joint([rows[i] for i in slow],[out[i] for i in slow])
    return dict(all=a,slow=b,passes=passes(a) and passes(b))

def calibrate(cache=False):
    ensure61()
    rows,z,g,raw=data('ajuste',cache)
    inv=inherit(rows,z,g,prior(z['x'],old.DEVICE))
    ext=[data(name,cache) for name in ('control','seguridad','frontera')]
    # Incluir controles aunque los otros lectores los hubiesen bloqueado.
    neg=np.array([r['T'] is None or r['start']+r['T']>r['at']+1.e-7 for r in (rows[i] for i in z['index'])])
    all_plans=[]
    for label,ids in GROUPS.items():
        v=estimate(fields(raw,label))
        controls=[(estimate(fields(x,label)),gg) for _,_,gg,x in ext]
        for rule in ['peak','concordant']:
            arm=dict(family=label,rule=rule,threshold=0.)
            def peak(p,mask):
                return float(np.max(p[rule][mask],initial=0.))
            peaks=[peak(v,neg&accept(v,g,arm))]+[peak(p,accept(p,q,arm)) for p,q in controls]
            # Elevar siempre el umbral por encima del control más convincente. Solo estudios sintéticos.
            arm['threshold']=float(np.ceil((max(peaks)+.025)*100.)/100.)
            direct=perf(rows,z,v,g,arm)
            more=perf(baseline(rows,inv),z,v,g,arm)
            assert all(not np.any(accept(p,q,arm)) for p,q in controls)
            assert direct['all']['newfp']==more['all']['newfp']==0
            viable=direct['passes'] and more['passes'] and bool(set(ids)&{2,3})
            all_plans.append(dict(policy=arm,maxima=peaks,direct=direct,combined=more,viable=viable))
            item=direct['all']['added']
            print(label,rule,np.round(peaks,3),arm['threshold'],item['valid'],item['hit'],
                  round(item['mae'] or -1.,3),more['slow']['added']['hit'],viable,flush=True)
    def rank(k):
        a=k['direct']['slow']['added']
        b=k['combined']['slow']['added']
        return (k['viable'],bool(set(GROUPS[k['policy']['family']])&{2,3}),min(a['hit'],b['hit']),
                a['hit'],a['precision'] or 0.,-(a['mae'] or 999.))
    best=max(all_plans,key=rank)
    policy=best['policy'].copy()
    if not best['viable']:policy['threshold']=2.
    print('Decisión de desarrollo',policy,flush=True)
    return dict(selected=policy,viable=best['viable'],candidates=all_plans,controls=[320,400,640,720],
                base60=tag(),prior=old.seal(),weights={p.name:digest(p) for p in weights()})

def main():
    torch.set_num_threads(2)
    lock=HERE/'candado.sha256'
    if lock.exists():raise ValueError('Experimento cerrado')
    config=calibrate('--cache' in sys.argv)
    save(ROOT/'propuesta.json',config)
    if '--cerrar' in sys.argv:
        if '--cache' in sys.argv:raise ValueError('Se requiere una inferencia íntegra para cerrar')
        save(HERE/'Politica.json',config)
        lock.write_text(signature()+'\n')
        print('Fijado',signature())
if __name__=='__main__':main()
