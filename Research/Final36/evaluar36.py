"""Métricas por tiempo de observación. Las repeticiones se enlazan por MP4 y por mano."""
from collections import Counter,defaultdict
from pathlib import Path
import csv
import json
import sys
import numpy as np
from escenarios36 import LABELS,ROOT
from banco36 import gather
from politica36 import decision,load,strict
from datos33 import save

EXTRA=['t90_2','t90_4.5','t90_5','t90_10']
DELAYS=['t90_1','t90_2','t90_3','t90_4.5','t90_5','t90_10']
AFTER=[k for k in LABELS if k.startswith('t99_')]


def apply(rows):
    p=load()
    for r in rows:
        out=decision(r,p)
        r.update(out)
        if strict(r,out):
            r['strict']=out['final']
        if 'final' in r:
            r['error']=abs(r['T']-r['final']) if r['T'] else None
    return rows


def primary(r):
    return r['reason']!='límite 40 s'


def integer(r):
    return r['T']>0 and r['duration']+1.e-7>=r['T']


def statistics(rows,method):
    pos=[r for r in rows if integer(r)]
    early=[r for r in rows if r['T']>r['duration']+1.e-7 or r['kind']=='rampa']
    ctrl=[r for r in rows if r['kind']=='control']
    ok=[r for r in pos if method in r]
    e=np.array([r[method]-r['T'] for r in ok])
    hits=int((abs(e)<.5).sum())
    v=dict(n=len(pos),read=len(ok),hits=hits,coverage=len(ok)/len(pos) if pos else None,
           accuracy=hits/len(ok) if ok else None,yieldAll=hits/len(pos) if pos else None,
           mae=float(abs(e).mean()) if ok else None,p95=float(np.quantile(abs(e),.95)) if ok else None,
           bias=float(e.mean()) if ok else None,controls=len(ctrl),fp=sum(method in r for r in ctrl),
           incomplete=len(early),premature=sum(method in r for r in early))
    if method in ('final','strict') and ok:
        v['contained']=sum(r['error']<=r['radius'] for r in ok)
        v['radiusMedian']=float(np.median([r['radius'] for r in ok]))
    return v


def unique(rows,method):
    ctrl=[r for r in rows if r['kind']=='control']
    missing=[r for r in rows if r['T']>r['duration']+1.e-7 or r['kind']=='rampa']
    ids={r['key'] for r in ctrl if method in r}
    new={r['key'] for r in ctrl if method in r and 'prev' not in r}
    return dict(controls=len({r['key'] for r in ctrl}),families=len({r['group'] for r in ctrl}),
                falseFiles=len(ids),falseFamilies=len({r['group'] for r in ctrl if method in r}),
                newFiles=sorted(new),fp=sum(method in r for r in ctrl),windows=len(ctrl),
                incomplete=len({r['key'] for r in missing}),
                earlyFiles=sorted({r['key'] for r in missing if method in r}),
                early=sum(method in r for r in missing))


def compare(rows,method,labels):
    # Considerar solo episodios observables en todos los instantes de este contraste.
    groups=defaultdict(dict)
    for r in rows:
        if r['label'] in labels and r['T']>0:
            groups[r['key']][r['label']]=r
    sets=[[g[k] for k in labels] for g in groups.values() if all(k in g for k in labels)]
    first=[];stable=[];complete=0
    for clips in sets:
        read=[r for r in clips if method in r]
        if read:
            first.append(read[0])
        complete+=len(read)==len(clips)
        for a,b in zip(clips,clips[1:]):
            if method in a and method in b and abs(a[method]-b[method])<=.25:
                stable.append((a,b))
                break
    return dict(n=len(sets),any=len(first),all=complete,
                first=dict(Counter(r['label'] for r in first)),
                firstHit=sum(abs(r[method]-r['T'])<.5 for r in first),
                stable=len(stable),stableHit=sum(max(abs(x[method]-x['T']) for x in ab)<.5 for ab in stable))


def drift(rows,method,k1,k2):
    g=defaultdict(dict)
    for r in rows:
        if r['T'] and r['label'] in (k1,k2):
            g[r['key']][r['label']]=r
    ab=[(v[k1],v[k2]) for v in g.values() if len(v)==2]
    same=[(a,b) for a,b in ab if method in a and method in b]
    d=np.array([b[method]-a[method] for a,b in same])
    dt=np.array([b['duration']-a['duration'] for a,b in same])
    ans=dict(n=len(ab),both=len(same),flips=sum((method in a)!=(method in b) for a,b in ab))
    if len(d):
        ans.update(median=float(np.median(abs(d))),bias=float(d.mean()),
                   p95=float(np.quantile(abs(d),.95)),slopeMedian=float(np.median(abs(d/dt))),
                   overQuarter=int((abs(d)>.25).sum()),overHalf=int((abs(d)>=.5).sum()))
    return ans


def bootstrap(rows,method,labels):
    # Cada remuestreo conserva todas las maniobras y duraciones de la mano.
    families=sorted({r['group'] for r in rows})
    ix={s:i for i,s in enumerate(families)}
    raw=np.zeros((len(families),4))
    for r in rows:
        if r['label'] not in labels or not integer(r):
            continue
        e=abs(r[method]-r['T']) if method in r else None
        raw[ix[r['group']]]+=[1,method in r,e is not None and e<.5,e or 0.]
    n=len(families)
    b=np.random.default_rng(361532).multinomial(n,np.ones(n)/n,size=5000)@raw
    out={}
    for name,i,j in [('coverage',1,0),('accuracy',2,1),('mae',3,1),('yieldAll',2,0)]:
        good=b[:,j]>0
        if good.any():
            out[name]=np.quantile(b[good,i]/b[good,j],[.025,.975]).tolist()
    return out


def summarize(data,with_ref,with_extra):
    rows=[r for r in data if primary(r)]
    main=[r for r in rows if r['label'] in LABELS]
    adult=[r for r in rows if r['label'] in AFTER]
    methods=['candidate','final','strict']+(['prev'] if with_ref else [])
    labels=LABELS+(EXTRA if with_extra else [])
    def measures(a,keys):
        return {k:statistics(a,k) for k in keys}
    summary=dict(windows=len(data),excluded=len(data)-len(rows),
                 files=len({r['key'] for r in rows}),families=len({r['group'] for r in rows}),
                 verified=sum(bool(r.get('verified')) for r in rows),
                 byTime={},slow={},after99={},controls={},stability={},uncertainty={})
    for label in labels:
        part=[r for r in rows if r['label']==label]
        use=methods+(['raw'] if with_ref and label in LABELS else [])
        summary['byTime'][label]=measures(part,use)
        summary['slow'][label]=measures([r for r in part if r['T']>=6.],use)
    groups={'under5':AFTER[:3],'5to10':AFTER[3:],'t90early':DELAYS[:4]}
    for name,times in groups.items():
        if name=='t90early' and not with_extra:
            continue
        group=[r for r in rows if r['label'] in times]
        summary['stability'][name]={k:compare(group,k,times) for k in methods}
        summary['uncertainty'][name]={k:bootstrap(group,k,times) for k in ['final','strict']}
    for k in methods:
        summary['controls'][k]=unique(rows,k)
    if with_ref:
        summary['controls']['raw']=unique(main,'raw')
    summary['variation99']={k:drift(rows,k,'t99_3.0','t99_10.0') for k in methods}
    if with_extra:
        summary['variation90']={k:drift(rows,k,'t90_3','t90_10') for k in methods}
    for name,select in [('todos',lambda r:True),('rapidos',lambda r:r['T']<3.),
                        ('3a6',lambda r:3.<=r['T']<6.),('6a8',lambda r:6.<=r['T']<8.),
                        ('8omas',lambda r:r['T']>=8.),('guante',lambda r:r['glove']),
                        ('sinGuante',lambda r:not r['glove']),('focoIntenso',lambda r:r['intense']),
                        ('tresDedos',lambda r:r['fingers']==3)]:
        summary['after99'][name]=measures([r for r in adult if select(r)],methods)
    summary['reasons']=dict(Counter(r['status'] for r in adult if r['T']))
    return summary


def export(path,rows):
    fields=['group','key','kind','label','T','rest','duration','start','onset','end','glove','intense',
            'fingers','neighbor','status','raw','prev','candidate','final','strict','error','radius',
            'time','history','old','future','passed','crossed','signal','witness','strength','steady',
            'plateau','uncertainty','verified']
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore')
        w.writeheader()
        w.writerows(rows)


def extra(kind):
    return list(map(json.loads,(ROOT/(kind+'.jsonl')).read_text().splitlines()))


def run(tag,reference=False,extended=False):
    data=apply(gather('examen',reference)+(extra('demora') if extended else []))
    s=summarize(data,reference,extended)
    export(ROOT/(tag+'.csv'),data)
    save(ROOT/(tag+'.json'),s)
    stress=apply(extra('estres'))
    export(ROOT/'rampas.csv',stress)
    save(ROOT/'rampas.json',{kind:{k:statistics([r for r in stress if r['kind']==kind],k)
                                  for k in ('candidate','final','strict')} for kind in ['muyLento','rampa']})
    for k,v in s['byTime'].items():
        a=v['final']
        print(k,a['n'],a['read'],a['hits'],round(a['mae'] or 0.,3),a['fp'],a['premature'],flush=True)


if __name__=='__main__':
    if '--parcial' in sys.argv:
        run('parcial')
    else:
        run('resultado',True,True)
