"""Corrección experimental de cambios tardíos. Las parejas solo existen al entrenar y puntuar."""
from collections import defaultdict
from hashlib import sha256
import json
import sys

import numpy as np
import torch
from torch.nn.functional import smooth_l1_loss

from datos33 import ROOT,read_bank,records,save,metrics
from decidir33 import load
from dilatar33 import EXTRA,NAME
from evaluar33 import run,same_prefix,sensitivity,paired
from red33 import Timer,distribution,ensemble,prepare,SEEDS
from series33 import signals
from simular33 import deficit
from auditar33 import identical

NEW=(33203,33211,33223)
KINDS=('base','tardia','inicio','ruido','medio')


def examples():
    bank='contraste'
    data=signals(bank)
    truth=records(bank)
    usable=data['reasons']==''
    groups=defaultdict(dict)
    for j,(k,d) in enumerate(zip(data['keys'][usable],data['hashes'][usable],strict=True)):
        r=truth[k]
        assert d==r['sha256'] and 570001<=r['seed']<=570168
        groups[r['seed']][r['kind']]=j
    sets=[[g.get(k,-1) for k in KINDS] for g in groups.values() if 'base' in g and 'tardia' in g]
    idx=np.array(sets)
    x=prepare(data['raw'],NAME)
    y=np.array([truth[k]['T'] for k in data['keys'][usable]],'f')
    print('Familias con par completo',len(idx),'seguimientos',len(y),flush=True)
    return x,y,idx


def train(seed,original,data):
    dst=ROOT/f'{NAME}-{seed}.pt'
    if dst.exists():
        return
    torch.manual_seed(seed)
    rng=np.random.default_rng(seed)
    dev='mps' if torch.backends.mps.is_available() else 'cpu'
    pre=torch.load(ROOT/f'{NAME}-{original}.pt',weights_only=True,map_location='cpu')
    net=Timer(True)
    net.load_state_dict(pre['weights'])
    # Estadísticos fijos. Una salida no puede tomar información del resto del grupo.
    net.to(dev).eval()
    x,y,idx=data
    x=torch.as_tensor(x)
    z=((x-pre['mean'])/pre['std']).clamp(-6.,6.).to(dev)
    t=x[:,:,-1].contiguous().to(dev)
    m=x[:,:,-2].contiguous().to(dev)
    target=torch.tensor(y).to(dev)
    opt=torch.optim.AdamW(net.parameters(),lr=.00043,weight_decay=.02)
    epochs=26
    sched=torch.optim.lr_scheduler.CosineAnnealingLR(opt,epochs,eta_min=.00004)
    for epoch in range(epochs):
        for batch in np.array_split(rng.permutation(idx),max(1,len(idx)//15)):
            a=torch.tensor(batch.clip(0).ravel(),device=dev)
            mask=torch.tensor((batch>=0).astype('f'),device=dev)
            opt.zero_grad(set_to_none=True)
            raw,_=net(z[a],m[a])
            yhat=distribution(raw,t[a])[0].reshape(-1,len(KINDS))
            ref=target[a].reshape_as(yhat)
            level=smooth_l1_loss(yhat,ref,beta=.43,reduction='none')
            loss=(mask*level).sum()/mask.sum()
            # Exigir contraste verdadero y penalizar el ruido y el cambio de comienzo.
            d=yhat-yhat[:,:1]-(ref-ref[:,:1])
            loss=loss+1.9*d[:,1].square().mean()+.95*(d[:,2:4].square()*mask[:,2:4]).mean()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(),2.)
            opt.step()
        sched.step()
    if not np.isfinite(float(loss.detach())):
        raise ValueError('Ajuste no finito')
    print(seed,round(float(loss.detach()),4),flush=True)
    torch.save(dict(weights=net.cpu().state_dict(),mean=pre['mean'],std=pre['std'],seed=seed,context=True),dst)


def checksum():
    return sha256(b''.join((ROOT/f'{NAME}-{seed}.pt').read_bytes() for seed in NEW)).hexdigest()


def inferred(bank):
    if bank not in ('ajuste','confirma'):
        raise ValueError('Partición incorrecta')
    data=signals(bank)
    valid=data['reasons']==''
    pred=ensemble(ROOT,NAME,data['raw'],NEW)[:,0]
    by=dict(zip(data['keys'][valid],pred,strict=True))
    rows=run(bank,load())
    use=[r for r in rows if 'total' in r]
    for r in use:
        r.update(candidate=float(by[r['key']]))
    return rows


def pairs(rows,end):
    d=defaultdict(dict)
    for r in rows:
        d[r['group']][r['kind']]=r
    return [(g['base'],g[end]) for g in d.values()]


def measure(rows,w,detail=False):
    # Rampa continua, independiente de la etiqueta de duración real.
    q=[r for r in rows if 'total' in r]
    for r in q:
        gate=float(np.clip((r['total']-6.40)/1.60,0.,1.))
        r['second']=r['total']+w*gate*(r['candidate']-r['total'])
    def stats(cond):
        part=[r for r in rows if cond(r)]
        return metrics([r.get('second') for r in part],[r['T'] for r in part])
    out=dict(long=stats(lambda r:r['kind'] in ('base','tardia')),
             middle=stats(lambda r:r['kind']=='medio'))
    deltas={}
    for k in ['tardia','ruido','inicio']:
        p=pairs(rows,k)
        use=[(r,s) for r,s in p if 'second' in r and 'second' in s]
        x=np.array([s['T']-r['T'] for r,s in use])
        y=np.array([s['second']-r['second'] for r,s in use])
        a=dict(n=len(p),both=len(use),flips=sum(('second' in r)!=('second' in s) for r,s in p))
        if k=='tardia':
            a.update(slope=float((x@y)/(x@x)),order=int(sum(y>0)),true=float(x.mean()),predicted=float(y.mean()))
        else:
            a.update(p95=float(np.quantile(abs(y),.95)),mean=float(abs(y).mean()))
        deltas[k]={r['group']:(u,v) for (r,s),u,v in zip(use,x,y,strict=True)}
        if detail:
            shadow=[({**r,'total':r['second']},{**s,'total':s['second']}) for r,s in use]
            z=sensitivity(shadow,noise=k!='tardia')['total']['values']['total']
            a.update(interval95=z['slopeCI' if k=='tardia' else 'p95CI'])
        out[k]=a
    common=sorted(deltas['tardia'].keys()&deltas['ruido'].keys())
    y=np.array([deltas['tardia'][i][1] for i in common])
    n=np.array([deltas['ruido'][i][1] for i in common])
    out['matched']=dict(n=len(common),signalOverNoise=float(y.mean()/np.sqrt(np.mean(n*n))),
                        wins=int((y>abs(n)).sum()))
    return out


def gates(ref,m):
    return dict(slope=m['tardia']['slope']>ref['tardia']['slope'],mae=m['long']['mae']<=ref['long']['mae'],
                middle=m['middle']['mae']<=ref['middle']['mae']+.03,
                noise=m['ruido']['p95']<=ref['ruido']['p95']+.05,
                inverse=m['inicio']['p95']<=ref['inicio']['p95']+.05)


def choose():
    rows=inferred('ajuste')
    controls=measure(rows,0.)
    values=[dict(weight=w,**measure(rows,w)) for w in [.10,.20,.35,.50,.70,1.]]
    ok=[m for m in values if all(gates(controls,m).values())]
    # Si ninguna pasa, cuantificar el intento de menor dosis solo como diagnóstico.
    best=max(ok,key=lambda m:m['tardia']['slope']) if ok else values[0]
    out=dict(selected=best['weight'],eligible=bool(ok),weights=checksum(),reference=controls,options=values)
    save(ROOT/'politicaB.json',out)
    print('selección',out['selected'],out['eligible'])


def confirm():
    choice=json.loads((ROOT/'politicaB.json').read_text())
    assert choice['weights']==checksum()
    bank='confirma'
    rows=inferred(bank)
    source=records(bank)
    exact=sum(identical(ROOT/bank/'clips',source[a['key']],source[c['key']]) for a,c in pairs(rows,'tardia'))
    ref=measure(rows,0.,True)
    out=measure(rows,choice['selected'],True)
    results=gates(ref,out)
    final=dict(eligible=choice['eligible'],prefixEqual=exact,weight=choice['selected'],reference=ref,
               candidate=out,gates=results,advance=choice['eligible'] and all(results.values()),
               goal=out['tardia']['interval95'][0]>=.70)
    save(ROOT/'confirmacionB.json',final)
    print('confirmación',results,ref['tardia']['slope'],out['tardia']['slope'])


if __name__=='__main__':
    torch.set_num_threads(2)
    if sys.argv[1]=='formar':
        data=examples()
        for s,p in zip(NEW,EXTRA,strict=True):
            train(s,p,data)
    elif sys.argv[1]=='elegir':
        choose()
    elif sys.argv[1]=='confirmar':
        confirm()
    else:
        raise SystemExit('formar | elegir | confirmar')
