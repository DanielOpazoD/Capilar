"""Medir cambios pareados de reloj, ruido y nuevas admisiones, sin ajustar parámetros."""
from collections import Counter,defaultdict
from pathlib import Path
import csv
import json
import sys
import numpy as np
import torch

from datos33 import EXAM,REPLAY,arrays,read_bank,save,report,confirm,quantile,finite
from decidir33 import load,apply
from red33 import ARMS,SEEDS
from series33 import ROOT,HIST

CLOCKS=['previo',*ARMS,'extra','mezcla']
BRANCHES=['previo','mezcla','adicional','total']
GROUPS={'menor3':(0,3),'3a6':(3,6),'6a8':(6,8),'8omas':(8,np.inf)}
NBOOT=5000


def run(bank,policy):
    rows=read_bank(bank)
    obs=[r for r in rows if not r['reason']]
    params=arrays(obs)
    vals,possible,radius=apply(*params[:-1],policy)
    extra=confirm(obs,possible)
    for j,r in enumerate(obs):
        if r['keep']:
            r.update(previo=r['prior'],mezcla=float(vals[j]))
            for arm,y in zip(CLOCKS[1:-1],r['pred'],strict=True):
                r[arm]=float(y[0])
        if extra[j]:
            r.update(rescue=True,adicional=float(vals[j]))
        r['possible']=bool(possible[j])
        if r['keep'] or extra[j]:
            r.update(total=float(vals[j]),radius=float(radius[j]))
    return rows


def group(r):
    return r['bank'],r['group']


def weights(rows):
    # La unidad es la escena, incluso en presencia de varias maniobras por escena.
    ids=sorted({group(r) for r in rows})
    unique={v:j for j,v in enumerate(ids)}
    ix=np.array([unique[group(r)] for r in rows])
    rng=np.random.default_rng(33521)
    b=np.zeros((NBOOT,len(ids)),np.int16)
    for bank in sorted({r['bank'] for r in rows}):
        j=[i for i,v in enumerate(ids) if v[0]==bank]
        b[:,j]=rng.multinomial(len(j),np.full(len(j),1/len(j)),size=NBOOT)
    return b,ix


def bounds(v):
    v=v[np.isfinite(v)]
    return [float(q) for q in np.quantile(v,[.025,.975])] if len(v) else None


def paired(rows):
    pos=[r for r in rows if r['T']]
    b,ix=weights(pos)
    calc={}
    hit={}
    out={}
    def pack(x):
        return b@np.bincount(ix,weights=x,minlength=b.shape[1])
    for m in ['previo','mezcla','total']:
        err=np.array([abs(r[m]-r['T']) if m in r else np.nan for r in pos])
        admitted=np.isfinite(err)
        hit[m]=err<.50
        count=pack(admitted)
        h=pack(hit[m])
        calc[m]=dict(mae=pack(np.nan_to_num(err))/count,accuracy=h/count,correct=h/pack(np.ones(len(pos))),
                     coverage=count/pack(np.ones(len(pos))))
        if m!='previo':
            out[m]=dict(gained=int((hit[m]&~hit['previo']).sum()),lost=int((~hit[m]&hit['previo']).sum()),
                        delta95={k:bounds(calc[m][k]-v) for k,v in calc['previo'].items()})
    return out


def same_prefix(rows,kind):
    by=defaultdict(dict)
    for r in rows:
        if not r['rep']:
            by[group(r)][r['kind']]=r
    pairs=[]
    for g in by.values():
        links={'nuevo':[('t4','t5')],'hist':[('senal0','senal4'),('senal1','senal5')],
               'fino':[('base','tardia')],'inverso':[('base','inicio')]}[kind]
        for a,c in links:
            if a in g and c in g:
                pairs.append((g[a],g[c]))
    return pairs


def duplicates(rows):
    mapping={r['key']:r for r in rows}
    other={(group(r),r['kind']):r for r in rows if not r['rep']}
    return [(mapping[r['original']] if r['original'] else other[(group(r),r['kind'])],r)
            for r in rows if r['rep'] and r['T']]


def sensitivity(pairs,noise=False,inverse=False):
    if not pairs:
        return {}
    h={}
    for label in ['previo','total']:
        both=[(a,c) for a,c in pairs if label in a and label in c]
        result=dict(n=len(pairs),both=len(both),flips=sum((label in a)!=(label in c) for a,c in pairs))
        h[label]=result
        if not both:
            continue
        a,c=zip(*both,strict=True)
        b,ix=weights(a)
        x=np.array([v['T']-u['T'] for u,v in both])
        if (noise or inverse) and np.any(abs(x)>1.e-5):
            raise ValueError('La duración cambió en una pareja de control')
        if not (noise or inverse) and np.any(x<=0):
            raise ValueError('Pareja mal ordenada')
        estimates={}
        for method in (CLOCKS if label=='previo' else ['total']):
            y=np.array([v[method]-u[method] for u,v in both])
            if noise or inverse:
                from evaluar31 import resampled_q
                p=resampled_q(abs(y),b[:,ix],.95)
                estimates[method]=dict(p95=quantile(abs(y)),p95CI=bounds(p),mean=finite(abs(y)),
                                       exceeds=int(sum(abs(y)>=.50)))
                if method=='control':
                    ref=p
                if method=='h2':
                    estimates[method]['relativeDropCI']=bounds(1.-p/np.maximum(ref,1.e-8))
            else:
                w=b[:,ix]
                slope=(w@(x*y))/(w@(x*x))
                estimates[method]=dict(slope=float((x@y)/(x@x)),slopeCI=bounds(slope),
                                       delta=finite(y),correct=int(sum(y>0)))
        result.update(values=estimates,true=finite(x))
    return h


def intervals(rows):
    used=[r for r in rows if r['T'] and 'total' in r]
    return dict(n=len(used),covered=sum(abs(r['total']-r['T'])<=r['radius'] for r in used),
                medianRadius=quantile([r['radius'] for r in used],.50))


def seed_stats(rows):
    q=[r for r in rows if r['keep'] and r['T']>=8.]
    if not q:
        return {}
    return {arm:[float(z) for z in np.abs(np.stack([r['seeds'][i]-r['T'] for r in q])).mean(0)]
            for i,arm in enumerate(ARMS)}


def check_site(bank,rows):
    lookup=json.loads((ROOT/(bank+'-audit.json')).read_text())['points']
    out={}
    for m in BRANCHES:
        data=[lookup[r['key']] for r in rows if r['bank']==bank and m in r and r['T']]
        out[m]=dict(n=len(data),center=sum(d['center'] for d in data),neighbor=sum(d['neighbor'] for d in data),
                    min95=sum(d['support']>=.95 for d in data),frames=sum(d['frames'] for d in data))
    return out


def onset(rows):
    out={}
    for m in BRANCHES:
        q=[r for r in rows if r['T'] and m in r]
        first=np.array([r['onset']-r['start'] for r in q])
        end=first+np.array([r[m]-r['T'] for r in q])
        out[m]=dict(startMAE=finite(abs(first)),startP95=quantile(abs(first)),startBias=finite(first),
                    endMAE=finite(abs(end)),endP95=quantile(abs(end)))
    return out


def summary(rows,kind):
    primary=[r for r in rows if not r['rep']]
    pos=[r for r in primary if r['T']]
    ctrl=[r for r in primary if not r['T']]
    detail={}
    subsets={k:[r for r in primary if lo<=r['T']<hi and r['T']] for k,(lo,hi) in GROUPS.items()}
    subsets.update(guante=[r for r in pos if r['glove']],sinGuante=[r for r in pos if not r['glove']])
    if kind=='nuevo':
        subsets.update(tres=[r for r in pos if r['n']==3],dos=[r for r in pos if r['n']==2],
                       vecino=[r for r in pos if r['neighbor']],alta=[r for r in pos if r['w']==240])
    if kind=='hist':
        subsets.update({b:[r for r in primary if r['bank']==b] for b in REPLAY})
    for name,values in subsets.items():
        detail[name]={m:report(values,m) for m in dict.fromkeys(CLOCKS+BRANCHES)}
    data=dict(videoCount=len(rows),families=len(set(map(group,primary))),
              overall={m:report(primary,m) for m in dict.fromkeys(CLOCKS+BRANCHES)},
              controls={m:report([r for r in rows if not r['T']],m) for m in BRANCHES},
              details=detail,changes=paired(pos),seedMAE8=seed_stats(pos),
              intervals=intervals(pos),noise=sensitivity(duplicates(rows),noise=True),
              late=sensitivity(same_prefix([r for r in primary if kind!='hist' or r['bank']=='final31'],kind)),
              notTracked=dict(Counter(r['reason'] for r in pos if r['reason'])),
              tracked=sum(not r['reason'] for r in pos),proposed=sum(r.get('possible',False) for r in pos),
              vetoed=sum(r.get('possible',False) and not r['rescue'] for r in pos),
              falseAlarms=[r['key'] for r in rows if not r['T'] and 'total' in r],
              newFalseAlarms=[r['key'] for r in rows if not r['T'] and r['rescue']])
    if kind!='hist':
        data.update(timing=onset(pos),site=check_site('examen' if kind=='nuevo' else 'lento',pos))
    if kind=='nuevo':
        data['noise240']=sensitivity(duplicates([r for r in rows if r['w']==240]),noise=True)
        data['controlTypes']={k:report([r for r in ctrl if r['kind']==k],'total') for k in sorted(set(r['kind'] for r in ctrl))}
        families=len(set(map(group,ctrl)))
        if not data['falseAlarms']:
            data['zeroUpper95Family']=1-.05**(1/families)
        data['oracleMAE8']=finite([abs(8.925-r['T']) for r in pos if r['T']>=8. and r['keep']])
    if kind=='fino':
        data['inverse']=sensitivity(same_prefix(primary,'inverso'),inverse=True)
        data['prefixIdentical']=sum(json.loads((ROOT/'lento-audit.json').read_text())['pairs'])
        data['ceiling']={m:dict(n=sum(r['T']>9.5 and m in r for r in pos),
                            atMost95=sum(r['T']>9.5 and m in r and r[m]<=9.5 for r in pos)) for m in CLOCKS+['total']}
    return data


def export(path,rows):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        fields=['key','bank','group','kind','T','glove','n','w','rep','reason','start','onset',
                'previo','mezcla','adicional','total','radius','sha256']
        writer=csv.DictWriter(f,fields,extrasaction='ignore')
        writer.writeheader()
        writer.writerows(rows)


def evaluate(kind):
    policy=load()
    banks={'nuevo':EXAM,'hist':REPLAY,'fino':['lento']}[kind]
    rows=sum((run(bank,policy) for bank in banks),[])
    summary_data=summary(rows,kind)
    export(ROOT/(kind+'.csv'),rows)
    save(ROOT/(kind+'.json'),summary_data)
    print(kind)
    for name in BRANCHES:
        d=summary_data['overall'][name]
        print(name,d['n'],d['read'],d['hits'],d['mae'],d['fp'],d['controls'])


if __name__=='__main__':
    torch.set_num_threads(2)
    for key in sys.argv[1:] or ['nuevo','hist','fino']:
        evaluate(key)
