"""No mezclar las copias con observaciones independientes."""
from collections import Counter
import csv, gzip, json, statistics, sys
from pathlib import Path
from datos import training
from generar import FORMATS,scenes,SEED,plan
from regla import addition
from Research.Fuentes19.generar import scenes as prior,SEEDS as prior_seeds
from Research.Cifras17.series import design, SEEDS as development_seeds
from Research.Local18.generar import batch, SEEDS as previous_seeds

def records(formats=FORMATS,seed=SEED):
    used={t.seed for g in prior_seeds for _,_,t in prior(g)}
    used.update(t.seed for g in development_seeds for _,_,t in design(g))
    used.update(t.seed for g in previous_seeds for _,_,t in batch(g))
    used.update(t.seed for _,_,t in plan("prueba",3831000041))
    used.update(s for s,_,_,_ in training())
    if seed!=SEED:used.update(t.seed for _,_,t in scenes(SEED))
    lab=list(csv.DictReader(open('build/original.csv')))
    for row,(_,i,t) in zip(lab,scenes(seed),strict=True):
        if (row['id']!=f'{i:04}' or int(row['seed'])!=t.seed or t.seed in used or
                row['registro']!=t.kind or row['scene']!=t.site or row['operator']!=t.operator or
                (t.kind!='control' and float(row['t90'])!=t.duration)): raise ValueError('Escena no prevista')
        used.add(t.seed)
    for fmt in formats:
        with gzip.open(Path('salida',fmt+'.jsonl.gz'),'rt') as file:
            for l,r in zip(lab[::1 if fmt=='original' else 2],map(json.loads,file),strict=True):
                if r['id']!=l['id'] or ('reason' in r)==('t' in r):raise ValueError('Registro incompleto')
                extra=addition(r)
                reading='t' in r
                err=mae=None
                if reading and l['registro']=='completo':
                    y=float(l['t90_visible'])
                    mae=abs(r['t']-y)
                    err=max(mae,abs(float(r['shown'].replace(',','.'))-y))
                yield dict(l,fmt=fmt,lectura=reading,t=r.get('t'),error=err,mae=mae,extra=extra,
                          antes=r.get('old',False),despues=r.get('old',False) or extra,
                          principal=r.get('point',False))

def counts(rows):
    pos=[r for r in rows if r['registro']=='completo']
    result=dict(n=len(rows),clases=Counter(r['registro'] for r in rows),
            lecturas=Counter(r['registro'] for r in rows if r['lectura']))
    for key in ('antes','despues','extra','principal'):
        measured=[r for r in pos if r[key]]
        errors=[r['error'] for r in measured]
        result[key]=dict(n=len(measured),aciertos=sum(e<.50 for e in errors),fallos=sum(e>=.5 for e in errors),
            borde=sum(.40<=e<.50 for e in errors),maximo=max(errors,default=None),
            mae=statistics.mean(r['mae'] for r in measured) if measured else None,
            controles=sum(r[key] for r in rows if r['registro']=='control'),
            cortes=sum(r[key] for r in rows if r['registro']=='corte'))
    return result

def report(rows):
    result={f:counts([r for r in rows if r['fmt']==f]) for f in FORMATS}
    result['pareado']=counts([r for r in rows if r['fmt']=='original' and int(r['id'])%2==0])
    for fmt in FORMATS[1:]:
        for i,k in enumerate(('moderada','intensa')):
            result[fmt+'_'+k]=counts([r for r in rows if r['fmt']==fmt and int(r['id'])%4==2*i])
    groups={'familia':lambda r:r['familia'],'operador':lambda r:'sin' if r['operator']=='sin_guante' else 'con',
            'dedos':lambda r:'varios' if r['scene'] in ('vecino','doble_campo','dedo_derecha','tres_dedos') else 'uno'}
    for k,fn in groups.items():
        orig=[r for r in rows if r['fmt']=='original' and r['registro']=='completo']
        result[k]={g:counts([r for r in orig if fn(r)==g]) for g in sorted(set(map(fn,orig)))}
    extra=[r for r in rows if r['extra']]
    result['nuevas_escenas']=len(set(r['seed'] for r in extra))
    result['adiciones']=[{k:r[k] for k in ('fmt','id','t','error','registro','familia','t90_visible')} for r in extra]
    result['pasa']=result['nuevas_escenas']>=5 and any(r['fmt']!='original' for r in extra) and all(
            r['registro']=='completo' and r['error']<.5 for r in extra)
    return result

if __name__=='__main__':
    result=report(list(records(seed=int(sys.argv[1]) if len(sys.argv)>1 else SEED)))
    print(json.dumps(result,indent=2,allow_nan=False,ensure_ascii=False))
