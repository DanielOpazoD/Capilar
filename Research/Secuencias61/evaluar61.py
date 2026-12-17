"""Métricas pareadas. Todas las tomas, con y sin lectura, permanecen en el denominador."""
import json
import numpy as np
from collections import Counter

def score(row,e):
    truth=row['T']
    ok=e is not None and truth is not None and e['at']+1.e-7>=row['start']+truth
    fp=e is not None and not ok
    error=abs(e['t90']-truth) if ok else None
    return dict(valid=ok,fp=fp,early=fp and truth is not None,hit=ok and error<.5,
                error=error,seconds=e['t90'] if e else None)

def rate(a,b):
    return a/b if b else None

def stats(s):
    n=len(s)
    yes=sum(r['T'] is not None for r,z in s)
    hits=sum(v['hit'] for r,v in s)
    errors=[v['error'] for r,v in s if v['valid']]
    false=sum(v['fp'] for r,v in s)
    early=sum(v['early'] for r,v in s)
    cnt=len(errors)
    return dict(total=n,crossings=yes,controls=n-yes,valid=cnt,coverage=rate(cnt,yes),
                hit=hits,precision=rate(hits,cnt),yield_hits=rate(hits,yes),
                fp=false,early=early,false_control=false-early,
                mae=float(np.mean(errors)) if errors else None,
                p90=float(np.quantile(errors,.9)) if errors else None)

def joint(rows,out):
    old=[score(r,r['base']) for r in rows]
    new=[score(r,e) for r,e in zip(rows,out,strict=True)]
    assert all(r['base'] is None or e==r['base'] for r,e in zip(rows,out))
    assert all(s['seconds'] is None or 0<s['seconds']<=10 for s in new)
    flags=[r['base'] is None and e is not None for r,e in zip(rows,out)]
    return dict(base=stats(list(zip(rows,old))),candidate=stats(list(zip(rows,new))),
             added=stats([(r,v) for r,v,a in zip(rows,new,flags) if a]),
             newfp=sum(a['fp'] and not b['fp'] for a,b in zip(new,old)))

def interval(rows,out):
    # Un sorteo es de manos completas, no de fotogramas ni de clips aislados.
    slow={}
    for r,e in zip(rows,out,strict=True):
        if (r['T'] or 0)<6:continue
        pair=slow.setdefault(r['seed'],[0,0])
        pair[0]+=int(score(r,e)['hit'])-int(score(r,r['base'])['hit'])
        pair[1]+=1
    pairs=np.array(list(slow.values()))
    rng=np.random.default_rng(61747)
    draws=pairs[rng.integers(len(pairs),size=(10000,len(pairs)))].sum(1)
    return np.quantile(draws[:,0]/draws[:,1],[.025,.975]).tolist()

def analyze(rows,out):
    labels=['lentos','rapidos','6-7','7-8','8-9','9+','guante','sinGuante','reflejo','sinReflejo',
            'simple','doble','pausa','activo','nulo','detenido','parcial']
    def groups(r):
        yield r['kind']
        if r['T']:
            if r['T']>=6:
                yield 'lentos'
                yield ['6-7','7-8','8-9','9+'][int(r['T'])-6]
                yield 'guante' if r['glove'] else 'sinGuante'
                yield 'reflejo' if r['spec'] else 'sinReflejo'
            else:yield 'rapidos'
    table={'total':joint(rows,out)}
    for k in labels:
        idx=[i for i,r in enumerate(rows) if k in set(groups(r))]
        if idx:table[k]=joint([rows[j] for j in idx],[out[j] for j in idx])
    ci=interval(rows,out)
    table['intervalo']=ci
    table['manos']=len(set(r['seed'] for r in rows))
    table['rechazos']=dict(Counter(r['reason'] for r in rows))
    table['falsosNuevos']=[dict(key=r['key'],kind=r['kind'],seconds=e['t90'],glove=r['glove'],
                                spec=r['spec'],why=r['why']) for r,e in zip(rows,out)
                          if score(r,e)['fp'] and not score(r,r['base'])['fp']]
    table['pass']=all(passes(table[k]) for k in ['total','lentos']) and ci[0]>0.
    return table

def passes(item):
    if item['newfp'] or (item['added']['precision'] or 0.)<.66:return False
    a,b=item['base'],item['candidate']
    return ((b['precision'] or 0.)>=(a['precision'] or 0.) and
            (a['mae'] is None or b['mae']<=a['mae']) and b['hit']>a['hit'])
