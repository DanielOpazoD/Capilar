"""Puntuación por clave y familia. No se aprende ningún parámetro durante la evaluación."""
from collections import Counter,defaultdict
from pathlib import Path
import csv
import json
import sys
import numpy as np

from decidir34 import load,predict
from red34 import ARMS
from datos34 import ROOT,HISTORY,OLD,EXAM,arrays,gather,save
from datos33 import report,finite,quantile
from evaluar33 import weights,bounds,GROUPS
from recuperar34 import attach

BANKS={'principal':EXAM,'historico':HISTORY,'transferencia':('transferencia',),
       'anterior':('examen','reto'),'lentos':('lento',),'finos':('confirma',)}
READOUT=('referencia','base','comun','senal','contorno','total')
CLOCKS=('base',*ARMS,'directo','comun')


def infer_bank(name,policy):
    rows=gather(name)
    good=[r for r in rows if not r['reason']]
    support=attach(rows,name) if name in EXAM else []
    legacy=name in OLD
    for part,renewed in ((good,False),(support,True)):
        if not part:
            continue
        q,x,t=arrays(part)
        y=predict(q,x,policy,legacy=legacy,renewed=renewed)
        for i,r in enumerate(part):
            if q['keep'][i] and not renewed:
                r['referencia']=float(q['prior'][i])
            if q['admit'][i]:
                r['base']=float(q['clock'][i])
                r['comun']=float(y['value'][i])
                r['directo']=float(y['joint'][i])
                for j,key in enumerate(ARMS):
                    r[key]=float(x[i,j,:,0].mean())
            if y['added'][i]:
                r['contorno' if renewed else 'senal']=float(y['value'][i])
            if y['admit'][i]:
                r['total']=float(y['value'][i])
                if not legacy:
                    r['radius']=float(y['radius'][i])
                if r['start'] is not None:
                    r['timing']=r['onset']-r['start']
    return rows


def change(rows,a,b):
    pos=[r for r in rows if r['T']]
    if not pos:
        return {}
    w,ix=weights(pos)
    def sums(x):
        return w@np.bincount(ix,weights=x,minlength=w.shape[1])
    vals={};hits={}
    for k in (a,b):
        errors=np.array([abs(r[k]-r['T']) if k in r else np.nan for r in pos])
        n=sums(np.ones(len(pos)))
        valid=np.isfinite(errors)
        hits[k]=errors<.5
        read=sums(valid)
        ok=sums(hits[k])
        vals[k]=dict(coverage=read/n,yieldAll=ok/n,accuracy=ok/read,mae=sums(np.nan_to_num(errors))/read)
    return dict(gained=int(sum(hits[b]&~hits[a])),lost=int(sum(hits[a]&~hits[b])),
                delta95={k:bounds(vals[b][k]-v) for k,v in vals[a].items()})


def pairs(rows,kind):
    slots=defaultdict(dict)
    bykey={r['key']:r for r in rows}
    for r in rows:
        if not r['rep']:
            slots[r['bank'],r['group']][r['kind']]=r
    if kind=='ruido':
        result=[]
        for r in rows:
            if r['rep'] and r['T']:
                s=slots[r['bank'],r['group']]
                a=bykey[r['original']] if r['original'] else s.get('base' if r['kind']=='ruido' else r['kind'])
                if not a or a['T']!=r['T']:
                    raise ValueError('Repetición mal emparejada')
                result.append((a,r))
        return result
    result=[]
    for (bank,key),d in slots.items():
        if kind=='historico':
            if bank=='final31' or (bank=='transferencia' and key.startswith('final31-')):
                result.extend([(d['senal0'],d['senal4']),(d['senal1'],d['senal5'])])
        elif kind in ('fino','amplio') and 't4' in d and d['t4']['fine']==(kind=='fino'):
            result.append((d['t4'],d['t5']))
        elif kind=='corto' and 'base' in d:
            result.append((d['base'],d['tardia']))
        elif kind=='inverso' and 'base' in d:
            result.append((d['base'],d['inicio']))
    return result


def paired_stats(data,zero=False):
    if not data:
        return {}
    out={}
    for label,methods in [('base',CLOCKS),('total',['total'])]:
        use=[(a,b) for a,b in data if label in a and label in b]
        out[label]=dict(n=len(data),both=len(use),flips=sum((label in a)!=(label in b) for a,b in data))
        if not use:
            continue
        w,ix=weights([a for a,b in use])
        w=w[:,ix]
        dt=np.array([b['T']-a['T'] for a,b in use])
        if (zero and np.any(dt!=0)) or (not zero and np.any(dt<=0)):
            raise ValueError('Cambio de duración inválido')
        for method in methods:
            y=np.array([b[method]-a[method] for a,b in use])
            if zero:
                from evaluar31 import resampled_q
                v=resampled_q(abs(y),w,.95)
                stats=dict(p95=quantile(abs(y)),p95CI=bounds(v),mean=finite(abs(y)),over=int(sum(abs(y)>=.50)))
            else:
                beta=(w@(y*dt))/(w@(dt*dt))
                stats=dict(slope=float((y@dt)/(dt@dt)),slopeCI=bounds(beta),order=int(sum(y>0)),
                           true=finite(dt),estimated=finite(y))
            out[label][method]=stats
    return out


def summary(rows):
    primary=[r for r in rows if not r['rep']]
    pos=[r for r in primary if r['T']]
    ctrl=[r for r in primary if not r['T']]
    def stats(g):
        return {m:report(g,m) for m in dict.fromkeys((*READOUT,*CLOCKS))}
    def alarms(data,k):
        return {r['key'] for r in data if not r['T'] and k in r}
    # Los resultados del reloj se limitan a las mismas claves, incluidas las falsas alarmas.
    if any(('base' in r)!=('comun' in r) or ('base' in r and 'total' not in r) for r in rows):
        raise ValueError('Cambió la admisión común')
    parts={k:[r for r in pos if lo<=r['T']<hi] for k,(lo,hi) in GROUPS.items()}
    parts.update(guante=[r for r in pos if r['glove']],sinGuante=[r for r in pos if not r['glove']],
                 tres=[r for r in pos if r['n']==3],dos=[r for r in pos if r['n']==2],
                 movil=[r for r in pos if r['sweep']>0],vecino=[r for r in pos if r['neighbor']],
                 alta=[r for r in pos if r['w']==240])
    for k in sorted({r['bank'] for r in primary}):
        if len({r['bank'] for r in primary})>1:
            parts[k]=[r for r in primary if r['bank']==k]
    data=dict(files=len(rows),families=len({(r['bank'],r['group']) for r in rows}),overall=stats(primary),
              details={k:stats(v) for k,v in parts.items() if v},alarms=sorted(alarms(primary,'total')),
              addedAlarms=sorted(alarms(rows,'total')-alarms(rows,'base')),
              lostAlarms=sorted(alarms(rows,'base')-alarms(rows,'total')),
              controls={k:report([r for r in ctrl if r['kind']==k],'total') for k in sorted({r['kind'] for r in ctrl})},
              notTracked=dict(Counter(r['reason'] for r in pos if r['reason'])),changes={})
    for a,b in [('base','comun'),('base','total'),('referencia','total'),('promedio','mapa'),('fijo','mapa')]:
        data['changes'][a+'-'+b]=change(primary,a,b)
    for k in ('ruido','historico','fino','amplio','corto','inverso'):
        group=pairs(rows,k)
        if group:
            data[k]=paired_stats(group,k in ('ruido','inverso'))
    if ctrl and not data['alarms']:
        families=len({(r['bank'],r['group']) for r in ctrl})
        data['zeroUpper95Family']=1.-.05**(1./families)
    time={}
    for k in READOUT:
        q=[r for r in pos if k in r and 'timing' in r]
        time[k]=dict(n=len(q),startMAE=finite([abs(r['timing']) for r in q]),
                     endMAE=finite([abs(r['timing']+r[k]-r['T']) for r in q]),
                     startP95=quantile([abs(r['timing']) for r in q]))
    data['time']=time
    ci=[r for r in pos if 'radius' in r]
    data['intervals']=dict(n=len(ci),covered=sum(abs(r['total']-r['T'])<=r['radius'] for r in ci),
                           medianRadius=quantile([r['radius'] for r in ci],.5))
    return data


def export(path,rows):
    keys=['bank','key','group','kind','rep','T','glove','n','w','reason','start','onset',
          *READOUT,'radius','directo',*ARMS,'digest']
    with path.open('w',encoding='utf-8-sig',newline='') as file:
        w=csv.DictWriter(file,keys,extrasaction='ignore')
        w.writeheader()
        w.writerows(rows)


def evaluate(test):
    rows=sum((infer_bank(b,load()) for b in BANKS[test]),[])
    result=summary(rows)
    save(ROOT/(test+'.json'),result)
    export(ROOT/(test+'.csv'),rows)
    print(test,flush=True)
    for k in (*READOUT,'directo'):
        s=result['overall'][k]
        print(k,s['read'],s['hits'],s['mae'],s['fp'],s['controls'],flush=True)


if __name__=='__main__':
    for test in sys.argv[1:] or BANKS:
        evaluate(test)
