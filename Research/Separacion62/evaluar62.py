"""Comparación indeformable de las dos rutas con sus lectores anteriores, por toma y por mano."""
from collections import Counter
import time,sys,json
import numpy as np
import torch
from inferir62 import (check,ROOT,HERE,old,GROUPS,fields,read_bank,guard,weights,forward,prior,inherit,save,digest)
from decision62 import accept,estimate,apply
from evaluar61 import analyze,joint,stats,score
from banco62 import TEST
from calibrar62 import baseline

def table(rows,out):
    t=analyze(rows,out)
    for key,idx in {
        'conGiro':[i for i,r in enumerate(rows) if r['dynamic'] and (r['T'] or 0)>=6],
        'sinGiro':[i for i,r in enumerate(rows) if not r['dynamic'] and (r['T'] or 0)>=6],
        'ambos':[i for i,r in enumerate(rows) if r['dynamic'] and r['spec'] and (r['T'] or 0)>=6],
        'sinAmbos':[i for i,r in enumerate(rows) if not r['dynamic'] and not r['spec'] and (r['T'] or 0)>=6]
    }.items():
        if idx:t[key]=joint([rows[i] for i in idx],[out[i] for i in idx])
    return t

def evaluate(rows,z,raw,previous,policy):
    g=guard(z)
    p=estimate(fields(raw,policy['family']))
    inv=inherit(rows,z,g,previous)
    base=[r['base'] for r in rows]
    direct=apply(rows,z,base,p,g,policy)
    cumulative=apply(rows,z,inv,p,g,policy)
    assert all(c==(a or b) for a,b,c in zip(inv,direct,cumulative,strict=True))
    index={i:j for j,i in enumerate(z['index'])}
    ok=accept(p,g,policy)
    reasons=[]
    for i,r in enumerate(rows):
        j=index.get(i)
        if base[i]:reason='heredada'
        elif not old.allow(r['why']):reason='veto'
        elif j is None:reason=r['reason']
        elif not g['ok'][j]:reason='referencia o contraste'
        elif not 5.5<=p['estimate'][j]<=9.1:reason='fuera del rango tardío'
        elif p['initial'][j]<=.25 or p['upper'][j]>=.10:reason='curva sin corroborar'
        elif not ok[j]:reason='confianza'
        else:reason='adicional'
        reasons.append(reason)
        if direct[i] and not base[i]:assert reason=='adicional'
    prior_rows=baseline(rows,inv)
    mismatches=[]
    for i,r in enumerate(rows):
        a,b=score(r,inv[i]),score(r,direct[i])
        if a['fp']!=b['fp']:
            mismatches.append(dict(key=r['key'],kind=r['kind'],fp61=a['fp'],fp62=b['fp']))
    report=dict(v61=table(rows,inv),direct=table(rows,direct),combined=table(prior_rows,cumulative),
                rejected=dict(Counter(reasons)),discordances=mismatches,
                rejectedSlow=dict(Counter(k for r,k in zip(rows,reasons) if (r['T'] or 0)>=6.)))
    report['ok']=report['direct']['pass'] and not any(x['fp62'] for x in mismatches)
    return report,dict(v61=inv,direct=direct,combined=cumulative,reason=reasons)

def correlation(a,b):
    # Correlación de variaciones en una misma escena, sin mezclar distintos niveles basales.
    a=a.astype(float)-a.astype(float).mean(1,keepdims=True)
    b=b.astype(float)-b.astype(float).mean(1,keepdims=True)
    k=np.sum(a*a)*np.sum(b*b)
    return float((a*b).sum()/np.sqrt(k)) if k>1.e-8 else None

def performance(rows,z,raw):
    y=z['aux']
    slow=np.array([(rows[i]['T'] or -1.) for i in z['index']])
    idx=slow>=6.
    def measure(k):
        o=fields(raw,k)
        m=estimate(o)
        err=np.abs(m['estimate'][idx]-slow[idx])
        d=o['d'].mean(0)
        result=dict(n=len(err),hit=int((err<.5).sum()),mae=float(err.mean()),
                  deficit=float(np.mean(abs(d[idx]-y[idx,:,0]))),pTrue=float(np.mean(m['event'][idx])),
                  pFalse=float(m['event'][slow<0].mean()))
        if k in ('optica','geometria','revision'):
            f=o['f'].mean(0)
            result['brillo']=correlation(f[:,:,1],y[:,:,4])
        if k in ('geometria','revision'):
            r=o['r'].mean(0)
            result['poseMAE']=np.mean(abs(r-y[:,:,1:4]),axis=(0,1)).tolist()
            result['poseNull']=np.mean(abs(y[:,:,1:4]),axis=(0,1)).tolist()
            result['correlation']=[correlation(r[:,:,i],y[:,:,1+i]) for i in range(3)]
        return result
    return {k:measure(k) for k in GROUPS}

def stress_test(z,raw,g,policy):
    a=estimate(fields(raw,policy['family']))
    idx=np.flatnonzero(accept(a,g,policy))
    if not len(idx):return {'n':0}
    result={'n':len(idx)}
    x=z['x'][idx]
    n=GROUPS[policy['family']]
    def study(y,ablate=''):
        inp=dict(x=y,**{k:z[k][idx] for k in ['q','rest','support']})
        tests=estimate(forward(y,weights(n),old.DEVICE,ablate=ablate))
        change=np.abs(tests['estimate']-a['estimate'][idx])
        keep=accept(tests,guard(inp),policy)
        return dict(survive=int(keep.sum()),medianChange=float(np.median(change)),large=int((keep&(change>=.25)).sum()))
    for name,b in old.invalidate(x):
        if name=='otraFalange':b[:,:,16:]=z['x'][(idx+17)%len(z['x']),:,16:]
        result[name]=study(b)
    for component in ('brillo','movimiento'):result[component]=study(x,component)
    return result

def run(name):
    assert name in TEST
    check()
    policy=json.loads((HERE/'Politica.json').read_text())['selected']
    start=time.monotonic()
    rows,z=read_bank(name)
    raw=forward(z['x'],weights(),old.DEVICE)
    previous=prior(z['x'],old.DEVICE)
    np.savez(ROOT/f'pred-{name}.npz',**raw,old=previous)
    table,decisions=evaluate(rows,z,raw,previous,policy)
    table['forced']=performance(rows,z,raw)
    table['stress']=stress_test(z,raw,guard(z),policy)
    table['hashes']={ext:digest(ROOT/(name+'.'+ext)) for ext in ('npz','json')}
    table['lock']=(HERE/'candado.sha256').read_text().strip()
    table['seconds']=time.monotonic()-start
    check()
    save(ROOT/f'out-{name}.json',decisions)
    save(HERE/f'{name}.json',table)
    print(name,table['direct']['total']['added'],table['stress'],flush=True)

if __name__=='__main__':
    torch.set_num_threads(2)
    for name in sys.argv[1:]:run(name)
