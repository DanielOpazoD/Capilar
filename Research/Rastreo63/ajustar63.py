"""El selector solo ve el ajuste y los controles de calibración."""
from hashlib import sha256
from itertools import product
import json,numpy as np
from inferir63 import HERE,ROOT,paths,digest,read,old,baseline,cached,check,save,estimate,summary
from decision63 import evidence,eligible,apply63
from evaluar61 import joint
from combinar62 import lock as anchor62

STAGES=('pre','fin','rev')

def signature():
    h=sha256(anchor62().encode())
    code=['Plan.md','banco63.py','campo63.py','oraculo63.py','modelo63.py','trabajo63.py','revision63.py',
          'pares63.py','frontera63.py','inferir63.py','evidencia63.py','decision63.py','ajustar63.py','Politica.json']
    for f in [HERE/k for k in code]+[w for phase in STAGES for w in paths(phase)]:
        h.update(f.name.encode()+b'\0'+sha256(f.read_bytes()).digest())
    return h.hexdigest()

def verify():
    check()
    if signature()!=(HERE/'candado.sha256').read_text().strip():raise ValueError('Cambió la comparación congelada.')
    return json.loads((HERE/'Politica.json').read_text())['selected']

def predictions(name):
    rows,z=read(name,verify=name!='frontera')
    raw=cached(name,'legacy')
    if name in ('limites','frontera'):
        assert all(r['T'] is None for r in rows)
        prior=[None]*len(rows)
        a=summary(raw['early']);b=estimate(raw)
    else:
        prior,a,b=baseline(rows,z,raw)
    stages=[cached(name,k) for k in STAGES]
    info={k:z[k] for k in ('x','q','support','rest','z','zr','qr')}
    q=evidence(info,a,b,stages)
    return rows,z,raw,prior,q,stages

def grid():
    for h,cap,score,agreement,extra in product([3.,3.5,4.,5.,6.,7.],[.15,.20,.25],[.40,.50,.60],[.6,.8],[False,True]):
        yield dict(horizon=h,tolerance=cap,score=score,agreement=agreement,finalCheck=extra)

def main():
    check()
    rows,z,_,base,q,_=predictions('ajuste')
    controls,_,_,_,n,_=predictions('limites')
    assert {r['seed'] for r in rows}==set(range(1902001,1902085))
    assert {r['seed'] for r in controls}==set(range(1903001,1903241))
    compare=[dict(r,base=e) for r,e in zip(rows,base)]
    candidates=[]
    for rule in grid():
        out=apply63(rows,z,base,q,rule)
        result=joint(compare,out)
        new=result['added']
        extra=sum(e is not None and r['base'] is None and r['spec'] and r['T'] is not None and
                  abs(e['t90']-r['T'])<.5 for e,r in zip(out,compare))
        bad=int(eligible(n,rule).sum())+result['newfp']
        qualified=not bad and new['hit']>=3 and new['precision']>=.8 and new['mae']<.35
        candidates.append(dict(policy=rule,extra=extra,new=new,false=bad,qualified=bool(qualified)))
    valid=[a for a in candidates if a['qualified']]
    if not valid:raise ValueError('Ninguna política pasó. Mantener solo 62.')
    # Preferir más aciertos con luz intensa y luego mejor rendimiento global.
    def key(x):
        a=x['new'];p=x['policy']
        return (x['extra'],2*a['hit']-a['valid'],-a['mae'],-p['horizon'],-p['tolerance'],
                p['score'],-p['agreement'],not p['finalCheck'])
    best=max(valid,key=key)
    selected=best['policy']
    path=HERE/'Politica.json'
    if path.exists():assert json.loads(path.read_text())['selected']==selected
    save(path,dict(selected=selected,screened=len(candidates),passed=len(valid),brightHits=best['extra'],
        adjustment=joint(compare,apply63(rows,z,base,q,selected)),hardControls=len(controls),newHardFalse=int(eligible(n,selected).sum())))
    (HERE/'candado.sha256').write_text(signature()+'\n')
    print(best,signature(),flush=True)
if __name__=='__main__':main()
