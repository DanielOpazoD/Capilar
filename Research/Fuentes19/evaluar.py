"""Cruzar las etiquetas únicamente después de cerrar cada predicción Swift."""
import csv, gzip, json, statistics, sys
from pathlib import Path
from collections import Counter
import numpy as np
from scipy.stats import beta
from generar import FORMATS, SEEDS, scenes
from entrenar import ROOT, fit, vector

def require(test,msg):
    if not test: raise ValueError(msg)

def seeds():
    result=set()
    for f in ['Color16/historico.jsonl.gz','Cifras17/desarrollo16.jsonl.gz']:
        with gzip.open(ROOT/'Research'/f,'rt') as stream:
            result.update(int(r['lab']['seed']) for r in map(json.loads,stream))
    from Research.Cifras17.series import design, SEEDS as old
    from Research.Local18.generar import batch, SEEDS as prev
    for name in old: result.update(t.seed for _,_,t in design(name))
    for name in prev: result.update(t.seed for _,_,t in batch(name))
    return result

def load(groups=SEEDS,formats=('',*FORMATS)):
    used=seeds()
    data=[]
    for group in groups:
        with open('build/'+group+'.csv') as stream:
            labels=list(csv.DictReader(stream))
        for l,(_,i,t) in zip(labels,scenes(group),strict=True):
            require(l['id']==f'{i:04}' and int(l['seed'])==t.seed and t.kind==l['registro']
                    and t.site==l['scene'] and t.operator==l['operator'] and t.family==l['familia']
                    and (t.kind=='control' or t.duration==float(l['t90'])), 'Etiquetas')
            require(t.seed not in used, 'Semilla repetida')
            used.add(t.seed)
        for fmt in formats:
            path=Path('salida',group+('_'+fmt if fmt else '')+'.jsonl')
            for l,r in zip(labels[::4 if fmt else 1],map(json.loads,path.read_text().splitlines()),strict=True):
                require(l['id']==r['id'],'Desalineación')
                kind=l['registro']
                point=r.get('point',False)
                candidate=r.get('candidate',False)
                require(('t' in r) != ('reason' in r),'Ausencia de resultado')
                if candidate:
                    require(r['score']>r['cut'] and r['glare']<3 and set(r['limits'])<={'cruce_y_ajuste','color_repetido'},'Falta de evidencia')
                extra=candidate and not point
                err=mae=None
                if 't' in r and kind=='completo':
                    target=float(l['t90_visible'])
                    shown=float(r['display'].replace(',','.'))
                    mae=abs(r['t']-target)
                    err=max(mae,abs(shown-target))
                data.append(dict(l,**r,fmt=fmt or 'original',grupo=group,base=point,propuesta=candidate,
                    extra=extra,unidas=point or candidate,retirada=point and not candidate,error=err,mae=mae,
                    disponible=point or r.get('priorOptional',False),lectura='t' in r))
    return data

def parity(rows):
    model,_,_=fit()
    selected=[r for r in rows if 'score' in r]
    require(bool(selected),'Sin puntuaciones')
    values=[vector(dict(colorFeatures=r['x'],seconds=r['t'])) for r in selected]
    swift=np.array([r['score'] for r in selected])
    delta=max(abs(model.predict_proba(np.array(values))[:,1]-swift))
    require(delta<1e-10,'Diferencia Python y Swift')
    return dict(n=len(values),max_delta=float(delta))

def metrics(rows,mode):
    cases=[r for r in rows if r['registro']=='completo']
    vals=[r for r in cases if r[mode]]
    err=[r['error'] for r in vals]
    good=sum(v<.5 for v in err)
    n=len(err)
    return dict(cifras=n,aciertos=good,fallos=n-good,
        cobertura=n/len(cases) if cases else None,
        cobertura_correcta=good/len(cases) if cases else None,
        mae=statistics.mean(r['mae'] for r in vals) if n else None,
        maximo=max(err,default=None),borde=sum(.4<=v<.5 for v in err),
        inferior95=float(beta.ppf(.025,good,n-good+1)) if good else 0.,
        controles=sum(r[mode] for r in rows if r['registro']=='control'),
        cortes=sum(r[mode] for r in rows if r['registro']=='corte'))

def summary(rows):
    counts=Counter(r['registro'] for r in rows)
    stats={k:metrics(rows,k) for k in ['base','propuesta','extra','retirada','unidas','disponible']}
    return dict(stats,n=len(rows),clases=counts,
                con_lectura=Counter(r['registro'] for r in rows if r['lectura']),
                limite_superior95_fp=1-.05**(1/counts['control']) if counts['control'] and
                stats['propuesta']['controles']==0 else None)

def report(rows):
    orig=[r for r in rows if r['fmt']=='original']
    derived=[r for r in rows if r['fmt']!='original']
    source={k:summary([r for r in rows if r['fmt']==k]) for k in FORMATS}
    twins=[r for r in orig if int(r['id'])%4==0]
    source['original_pareado']=summary(twins)
    view={'originales':summary(orig),'derivados':summary(derived),'formatos':source,
          'lotes':{g:summary([r for r in orig if r['grupo']==g]) for g in SEEDS},
          'paridad':parity(rows)}
    for label,fn in [('familia',lambda r:r['familia']),('fps',lambda r:r['fps']),
                     ('guante',lambda r:'sin' if r['operator']=='sin_guante' else 'con'),
                     ('dedos',lambda r:'varios' if r['scene'] in ('vecino','doble_campo','dedo_derecha','tres_dedos') else 'uno')]:
        valid=[r for r in orig if r['registro']=='completo']
        view[label]={g:summary([r for r in valid if fn(r)==g]) for g in sorted(set(map(fn,valid)))}
    groups={}
    for r in twins+derived:groups.setdefault(r['seed'],[]).append(r)
    require(len(groups)==300 and all(len(v)==4 for v in groups.values()),'Faltan pares')
    view['por_escena']={}
    for mode in ['base','propuesta','extra']:
        seen=[v for v in groups.values() if v[0]['registro']=='completo' and any(r[mode] for r in v)]
        view['por_escena'][mode]=dict(al_menos_una=len(seen),
                en_cuatro=sum(all(r[mode] for r in v) for v in seen),
                algun_fallo=sum(any(r[mode] and r['error']>=.5 for r in v) for v in seen))
    view['fallos_propuesta']=[{k:r[k] for k in ('id','grupo','fmt','extra','t','error','registro')} for r in rows
                    if r['propuesta'] and (r['registro']!='completo' or r['error']>=.5)]
    view['apta_comparacion']=all(b['propuesta']['aciertos']>b['base']['aciertos'] and
                not any(b['extra'][k] for k in ['fallos','cortes','controles']) for b in [view['originales'],view['derivados']])
    return view

if __name__=='__main__':
    print(json.dumps(report(load()),indent=2,ensure_ascii=False,allow_nan=False))
