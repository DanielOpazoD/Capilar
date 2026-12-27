"""Examen cerrado de T90. Una fila por clip, incluidos rechazos y controles."""
from collections import defaultdict
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys
import numpy as np
import torch
from scipy.stats import beta
import compacta30
from banco30 import TEST,register
from datos30 import load
from evaluar26 import read
from integridad29 import cases
from predecir30 import inputs,apply

METHODS=('old','linear','same','main','relaxed','compact')
LIMIT=.50


def verify(b,manifest):
    for line in manifest.read_text().splitlines():
        digest,name=line.split()
        if sha256((b/name).read_bytes()).hexdigest()!=digest:
            raise ValueError('Ha cambiado '+name)


def predict(b,s,params,truth):
    keys,hashes,t,q,w=inputs(b,s,params)
    if any(truth[k]['hash']!=d for k,d in zip(keys,hashes,strict=True)):
        raise ValueError('Identidad incompatible')
    pred=apply(t,q,w,params)
    compact=compacta30.infer(b,load(b,s)[2])
    return {k:dict(row,compact=c) for k,row,c in zip(keys,pred,compact,strict=True)}


def sample(b,s,params):
    rows=cases(b,s)
    est=predict(b,s,params,{r['key']:r for r in rows})
    for r in rows:
        p=r.pop('p')
        e=est.get(r['key'],{})
        old=p.get('time29')
        same=e.get('candidate',old) if old is not None else None
        r.update(T=None if r['control'] else r['cfg']['t90'],old=old,linear=p.get('simple'),
                 same=same,tracked=bool(e),interval=e.get('interval'),score=e.get('score'),
                 **{k:e.get(k) for k in ('main','relaxed','compact')})
        if (r['linear'] is None)!=(old is None):
            raise ValueError('Admisión alterada en el modelo lineal')
        if any(r[k] is not None and (not np.isfinite(r[k]) or r[k]<=0) for k in METHODS):
            raise ValueError('Cifra no válida')
    return rows


def error(r,k):
    if r['T'] is not None and r[k] is not None:
        return abs(r[k]-r['T'])


def hit(r,k):
    e=error(r,k)
    return e is not None and e<LIMIT


def ratio(a,b):
    return float(a/b) if b else None


def describe(rows,k):
    signals=[r for r in rows if not r['control']]
    n=len(signals)
    ctrl=[r for r in rows if r['control']]
    fp=[r for r in ctrl if r[k] is not None]
    ng=len(set(r['group'] for r in ctrl))
    fg=len(set(r['group'] for r in fp))
    dev=np.array([r[k]-r['T'] for r in signals if r[k] is not None])
    e=abs(dev)
    m=len(e)
    h=int((e<LIMIT).sum())
    return dict(n=n,tracked=sum(r['tracked'] for r in signals),read=m,hits=h,coverage=ratio(m,n),
                accuracy=ratio(h,m),yieldRate=ratio(h,n),mae=float(e.mean()) if m else None,
                bias=float(dev.mean()) if m else None,p90=float(np.quantile(e,.9)) if m else None,
                large=int((e>=2).sum()),controls=len(ctrl),fp=len(fp),fpr=ratio(len(fp),len(ctrl)),
                families=ng,errFamilies=fg,
                upperFamily95=float(beta.ppf(.95,fg+1,ng-fg)) if ng>fg else 1. if ng else None)


def transitions(rows):
    common=[r for r in rows if r['old'] is not None and r['main'] is not None]
    gained=[r for r in rows if r['old'] is None and r['main'] is not None]
    lost=[r for r in rows if r['old'] is not None and r['main'] is None]
    return dict(common={k:describe(common,k) for k in ('old','main')},
                gained=describe(gained,'main'),lost=describe(lost,'old'),
                fallback=sum(not r['tracked'] and r['old'] is not None for r in rows),
                newFP=[r['key'] for r in gained if r['control']],
                removedFP=[r['key'] for r in lost if r['control']])


def intervals(rows):
    use=[r for r in rows if not r['control'] and r['interval'] is not None]
    if not use:
        return {}
    w=[]
    groups=defaultdict(list)
    for r in use:
        a,c=r['interval']
        if not a<=r['main']<=c:
            raise ValueError('Intervalo inconsistente')
        w.append(c-a)
        groups[r['group']].append(a<=r['T']<=c)
    return dict(n=len(w),medianWidth=float(np.median(w)),meanWidth=float(np.mean(w)),
                coverage=sum(map(sum,groups.values()))/len(w),families=len(groups),
                allCovered=sum(map(all,groups.values()))/len(groups))


def repeat(b,params):
    truth=read(b/'cal30/truth.jsonl',960)
    copies=read(b/'ruido30/truth.jsonl',720)
    ids={v['key'] for v in truth.values() if not v['control']}
    if {r['original'] for r in copies.values()}!=ids:
        raise ValueError('Referencias ausentes')
    seen={v['noiseSeed'] for v in truth.values()}
    digests={v['hash'] for v in truth.values()}
    for k,r in copies.items():
        src=truth[r['original']]
        if (r['noiseSeed'] in seen or r['hash'] in digests or
            any(src[p]!=v for p,v in r.items() if p not in ('key','original','noiseSeed','hash')) or
            sha256((b/'ruido30/clips'/(k+'.mp4')).read_bytes()).hexdigest()!=r['hash']):
            raise ValueError('Repetición incompatible')
        seen.add(r['noiseSeed'])
        digests.add(r['hash'])
    a=predict(b,'cal30',params,truth)
    c=predict(b,'ruido30',params,copies)
    pairs=[(a.get(r['original'],{}).get('main'),c.get(k,{}).get('main')) for k,r in copies.items()]
    d=[abs(x-y) for x,y in pairs if x is not None and y is not None]
    return dict(pairs=len(pairs),admitted=len(d),changes=sum((x is None)!=(y is None) for x,y in pairs),
                median=float(np.median(d)),q95=float(np.quantile(d,.95)))


def late(rows,q95):
    families=defaultdict(dict)
    for r in rows:
        if r['series']=='final30' and not r['control']:
            families[r['group']][r['variant']]=r
    def test(j,k,shared):
        pairs=[(g['senal'+str(j)],g['senal'+str(4+j%2)]) for g in families.values()]
        use=[(a,c) for a,c in pairs if a[k] is not None and c[k] is not None
             and (not shared or all(r[z] is not None for r in (a,c) for z in ('old','main')))]
        if not use:
            return dict(total=len(pairs),n=0)
        x=np.array([c['T']-a['T'] for a,c in use])
        y=np.array([c[k]-a[k] for a,c in use])
        if x.min()<=0:
            raise ValueError('Orden de pares')
        w=np.random.default_rng(30711+j).multinomial(len(x),np.full(len(x),1/len(x)),size=10000)
        slopes=(w@(x*y))/(w@(x*x))
        return dict(total=len(pairs),n=len(x),correct=int((y>0).sum()),overNoise=int((y>q95).sum()),
                    slope=float(x@y/(x@x)),ci=np.quantile(slopes,[.025,.975]).tolist(),
                    above95=float(np.mean(y>q95)),realDiff=float(x.mean()),meanDiff=float(y.mean()))
    return {name:{k:test(j,k,False) for k in METHODS}|
            {'common_'+k:test(j,k,True) for k in ('old','main')}
            for j,name in enumerate(['short','shortLight','middle','middleLight'])}


def bootstrap(rows,draws=10000):
    # Cada familia viaja entera en cada réplica. Misma muestra para los tres lectores.
    groups=defaultdict(list)
    for r in rows:
        groups[r['group']].append(r)
    ids=sorted(groups)
    rng=np.random.default_rng(301216)
    w=np.zeros((draws+1,len(ids)),dtype='f')
    w[0]=1
    for s in TEST:
        idx=[j for j,g in enumerate(ids) if g[0]==s]
        if idx:
            w[1:,idx]=rng.multinomial(len(idx),np.full(len(idx),1/len(idx)),size=draws)
    def pack(g,k):
        pos=[r for r in g if not r['control']]
        use=[r for r in pos if r[k] is not None]
        slow=[r for r in pos if r['T']>=6.]
        ss=[r for r in slow if r[k] is not None]
        shared=[r for r in use if r['old'] is not None and r['main'] is not None]
        return [len(pos),len(use),sum(hit(r,k) for r in use),sum(error(r,k) for r in use),
                len(g)-len(pos),sum(r['control'] and r[k] is not None for r in g),
                len(slow),len(ss),sum(hit(r,k) for r in ss),sum(error(r,k) for r in ss),
                len(shared),sum(error(r,k) for r in shared)]
    vals={}
    for k in ('old','main','same'):
        data=np.array([pack(groups[g],k) for g in ids],float)
        n,m,h,e,nc,fp,s,a,t,z,common,cerr=(w@data).T
        vals[k]=dict(yieldRate=h/n,coverage=m/n,accuracy=h/m,mae=e/m,fpr=fp/nc,
                     slowYield=t/s,slowAccuracy=t/a,slowCoverage=a/s,slowMae=z/a,commonMAE=cerr/common)
    def summary(x):
        return [float(x[0]),*np.quantile(x[1:],[.025,.975]).tolist()]
    out={k:{name:summary(v) for name,v in group.items()} for k,group in vals.items()}
    for k in ('main','same'):
        out[k+'Delta']={m:summary(v-vals['old'][m]) for m,v in vals[k].items()}
    return out


def write_csv(folder,rows):
    def line(r):
        d=dict(banco=r['series'],escena=r['group'][1]+1,id=r['key'],variante=r['variant'],
               control=int(r['control']),guante=int(r['cfg']['glove']),vecino=int(r['cfg']['neighbor']),
               T90_simulado_s=r['T'],seguimiento30=int(r['tracked']))
        for k,name in zip(METHODS,['29','lineal','misma_admision','30','permisivo','compacto'],strict=True):
            d['T90_'+name+'_s']=r[k]
            d['error_abs_'+name+'_s']=error(r,k)
        d['inferior30_s'],d['superior30_s']=r['interval'] or [None,None]
        d['sha256']=r['hash']
        return d
    with (folder/'Mediciones.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(line(rows[0])))
        writer.writeheader()
        writer.writerows(map(line,rows))


def examine(b,out,manifest):
    for filename in ('congelado30.sha256','compacta.sha256'):
        verify(b,manifest/filename)
    register()
    params=json.loads((b/'modelo30.json').read_text())
    noise=repeat(b,params)
    rows=[]
    for s in TEST:
        rows.extend(sample(b,s,params))
        print(s,'listo',flush=True)
    if len(rows)!=5328 or len({r['key'] for r in rows})!=5328 or sum(r['control'] for r in rows)!=1920:
        raise ValueError('Examen incompleto')
    groups={'total':rows}
    groups.update({s:[r for r in rows if r['series']==s] for s in TEST})
    for label,start,end in [('short',0,6),('slow',6,100),('lt3',0,3),('3to4',3,4),('4to5',4,5),
                            ('5to6',5,6),('6to8',6,8),('ge8',8,100)]:
        groups[label]=[r for r in rows if not r['control'] and start<=r['T']<end]
    for feature in ['glove','neighbor']:
        for v in [True,False]:
            groups[feature+str(v)]=[r for r in rows if r['cfg'][feature]==v]
    groups['both']=[r for r in rows if r['cfg']['glove'] and r['cfg']['neighbor']]
    report=dict(summary={key:{k:describe(sub,k) for k in METHODS} for key,sub in groups.items()},
                changes=transitions(rows),intervals={s:intervals(g) for s,g in groups.items()},
                noise=noise,late=late(rows,noise['q95']),bootstrap=bootstrap(rows))
    out.mkdir(exist_ok=True,parents=True)
    write_csv(out,rows)
    (out/'Resultados.json').write_text(json.dumps(report,allow_nan=False,indent=2)+'\n')
    return report


if __name__=='__main__':
    torch.set_num_threads(2)
    b=Path(sys.argv[1])
    res=examine(b,Path(sys.argv[2]),Path(sys.argv[3]) if len(sys.argv)>3 else Path(__file__).parent)
    for k,v in res['summary']['total'].items():
        print(k,*[v[x] for x in ('read','hits','fp','mae')])
