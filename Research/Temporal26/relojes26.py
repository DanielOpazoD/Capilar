"""Puntuación de relojes cruzados y salida cruda de los dos tipos de red en controles."""
from pathlib import Path
import csv
import sys
import json
import joblib
import numpy as np
import torch
from auditoria26 import COUNTS,ALL,load,run,predictions,predict
from evaluar26 import performance,avg,q,group_by_scene,split_check,bootstrap
from lector26 import bundle,infer

SPLIT='cruzados'
COUNTS[SPLIT]=(336,1680)


def raw(root,rows,s):
    with np.load(root/(s+'.npz')) as data:
        keys=data['keys'].tolist()
        hashes=data['hashes'].tolist()
        values=infer(data['x'],bundle(root/'duracion'))[0]
    records={r['key']:r for r in rows}
    for k,h,x in zip(keys,hashes,values):
        if records[k]['hash']!=h:
            raise ValueError('Identidad de sensor')
        records[k]['p']['unfiltered']=x['net']


def corr_stats(groups,k,weights):
    # Sumas por escena para no tratar nulos hermanos como independientes.
    m=np.zeros((len(groups),6))
    for i,g in enumerate(groups):
        for row in g.values():
            x,y=row['gloss'],row['p'].get(k)
            if row['control'] and x is not None and y is not None:
                m[i]+=[1,x,y,x*x,y*y,x*y]
    def corr(terms):
        n,x,y,xx,yy,xy=terms.T
        return (n*xy-x*y)/np.sqrt((n*xx-x*x)*(n*yy-y*y))
    return dict(n=int(m[:,0].sum()),pearson=round(float(corr(m.sum(axis=0))),5),
                interval=np.quantile(corr(weights@m),[.025,.975]).round(5).tolist())


def slope(groups,k,weights):
    gram=np.zeros((len(groups),3,3))
    rhs=np.zeros((len(groups),3))
    n=0
    for i,g in enumerate(groups):
        for name in ('ab','ba'):
            r=g[name]
            value=r['p'].get(k)
            if value is not None:
                x=np.array([1.,r['cfg']['t90'],r['gloss']])
                gram[i]+=np.outer(x,x)
                rhs[i]+=x*value
                n+=1
    params=np.linalg.solve(gram.sum(axis=0),rhs.sum(axis=0))
    boot=np.linalg.solve((weights@gram.reshape(len(gram),-1)).reshape(-1,3,3),
                         (weights@rhs)[:,:,None])[:,:,0]
    ci=np.quantile(boot,[.025,.975],axis=0)
    return dict(n=n,params=params.round(5).tolist(),interval=ci.round(5).tolist())


def pairs(groups,k):
    diffs,order=[],[]
    for g in groups:
        a,b,c=[g[tag]['p'].get(k) for tag in ('ab','ba','limpio')]
        if a is not None and c is not None:
            diffs.append(abs(a-c))
        if a is not None and b is not None:
            order.append((a-b)*(g['ab']['cfg']['t90']-g['ba']['cfg']['t90'])>0)
    return dict(n=len(order),ordered=sum(order),cleanN=len(diffs),median=q(diffs),
                mean=avg(diffs),within=sum(d<=.2 for d in diffs))


def report(rows):
    groups=group_by_scene(rows)
    if len(groups)!=336 or len(set(r['noiseSeed'] for r in rows))!=1680:
        raise ValueError('Duplicación de ruido o de escenas')
    weights=np.random.default_rng(26063).multinomial(len(groups),np.full(len(groups),1/len(groups)),10000)
    data=dict(raw={k:corr_stats(groups,k,weights) for k in ['net','unfiltered']})
    for k in ALL:
        total=performance(rows,k)
        bycam={c:performance([r for r in rows if r['camera']==c],k) for c in sorted({r['camera'] for r in rows})}
        added=[[r['group']+1,r['variant'],r['camera']] for r in rows if
               r['control'] and r['p'].get(k) is not None and r['p']['old'] is None]
        split={str(b):pairs([g for g in groups if g['ab']['matched']==b],k) for b in (False,True)}
        signed=[r['p'][k]-r['cfg']['t90'] for r in rows if not r['control'] and r['p'].get(k) is not None]
        mid=[r for r in rows if r['control'] and 2<=r['gloss']<5.8]
        data[k]=dict(total=total,delta=bootstrap(groups,'old',k),byCamera=bycam,pairs=pairs(groups,k),
                     signed=avg(signed),slope=slope(groups,k,weights),extraFP=added,shape=split,
                     middleControls=performance(mid,k))
    return data


def evaluate(w,out):
    split_check(w)
    _,threshold=joblib.load(w/'cromatico.joblib')
    rows=load(w,SPLIT,threshold)
    raw(w,rows,SPLIT)
    metrics=report(rows)
    (out/'Relojes.json').write_text(json.dumps(metrics,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
    with (out/'Relojes.csv').open('w',newline='',encoding='utf-8-sig') as f:
        wr=csv.writer(f)
        wr.writerow(['escena','id','perfil','variante','misma_ley','control','T90_s','reflejo_s','T25_s',
                     'T26A_s','T26B_s','T26C_s','T26D_s','T26E_s','red_cruda_s','red_condicionada_cruda_s','sha256'])
        for r in rows:
            wr.writerow([r['group']+1,r['key'],r['camera'],r['variant'],int(r['matched']),int(r['control']),
                         None if r['control'] else r['cfg']['t90'],r['gloss'],
                         *[r['p'].get(k) for k in (*ALL,'net','unfiltered')],r['hash']])
    for k in ALL:
        m=metrics[k]
        print(k,m['total'],m['pairs'],m['slope']['params'],len(m['extraFP']))
    print(metrics['raw'],metrics['dual']['slope'],metrics['dual']['delta'])


if __name__=='__main__':
    torch.set_num_threads(4)
    w,out=map(Path,sys.argv[1:3])
    if '--generar' in sys.argv:
        run(w,SPLIT)
        predictions(w,SPLIT)
        predict(w,SPLIT)
    evaluate(w,out)
