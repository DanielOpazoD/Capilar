"""Las referencias solo se usan una vez calculadas las dos decisiones."""
from collections import Counter
import csv,gzip,json,sys
from pathlib import Path
from statistics import mean
from generar import scenes
from replica import replica
from puente import addition,accept
from datos import training
from Research.Cruce20.generar import scenes as previous
from Research.Fuentes19.generar import SEEDS,scenes as prior
from Research.Local18.generar import SEEDS as seeds18,batch
from Research.Cifras17.series import design, SEEDS as seeds17

def records(root):
    root=Path(root)
    used={s for s,_,_,_ in training()}
    for sets,gen in (([3931000041,3941000041],previous),(SEEDS,prior),(seeds18,batch),(seeds17,design)):
        for k in sets:used.update(t.seed for _,_,t in gen(k))
    for folder,plan,formats in [(root,scenes,('original','hevc','h264')),(root/'replica',replica,('original',))]:
        lab=list(csv.DictReader(open(folder/'build/original.csv')))
        for r,(_,i,t) in zip(lab,plan(),strict=True):
            if (int(r['seed'])!=t.seed or t.seed in used or r['id']!=f'{i:04}' or t.kind!=r['registro']
                or t.site!=r['scene'] or t.operator!=r['operator'] or t.variant!=r['variante']
                or (t.kind!='control' and float(r['t90'])!=t.duration)):raise ValueError('Escena inesperada')
            used.add(t.seed)
        for fmt in formats:
            file=folder/'salida'/(fmt+'.jsonl.gz')
            with gzip.open(file) as rows:
                for l,r in zip(lab[::1 if fmt=='original' else 4],map(json.loads,rows),strict=True):
                    if r['id']!=l['id'] or ('reason' in r)==('t' in r):raise ValueError('Fila no válida')
                    old=r.get('old',False) or addition(r)
                    extra=not old and accept(r)
                    err=mae=None
                    if 't' in r and l['registro']=='completo':
                        y=float(l['t90_visible'])
                        mae=abs(r['t']-y)
                        err=max(mae,abs(float(r['shown'].replace(',','.'))-y))
                    yield dict(l,source='replica' if folder!=root else fmt,read='t' in r,
                         prior=old,now=old or extra,extra=extra,main=r.get('point',False),t=r.get('t'),
                         error=err,absolute=mae,reason=r.get('reason'),spatial=r.get('spatial'))

def counts(rows):
    pos=[r for r in rows if r['registro']=='completo']
    out=dict(total=len(rows),clases=Counter(r['registro'] for r in rows),
         lecturas=Counter(r['registro'] for r in rows if r['read']),
         rechazos=Counter(r['reason'] for r in pos if not r['read']))
    for key in ['main','prior','now','extra']:
        a=[r for r in pos if r[key]]
        out[key]=dict(n=len(a),ok=sum(r['error']<.50 for r in a),maximo=max((r['error'] for r in a),default=None),
            mae=mean(r['absolute'] for r in a) if a else None,
            controles=sum(r[key] for r in rows if r['registro']=='control'),
            cortes=sum(r[key] for r in rows if r['registro']=='corte'))
    return out

def report(rows):
    result={k:counts([r for r in rows if r['source']==k]) for k in ['original','replica','hevc','h264']}
    raw=[r for r in rows if r['source'] in ('original','replica')]
    result['ambos']=counts(raw)
    result['pareado']=counts([r for r in raw if r['source']=='original' and int(r['id'])%4==0])
    for k,fn in [('tamano',lambda r:r['variante']),('retencion',lambda r:'pausas' if float(r['retencion']) else 'continua'),
                ('guantes',lambda r:'sin' if r['operator']=='sin_guante' else 'con'),
                ('dedos',lambda r:'varios' if r['scene'] in ('vecino','doble_campo','dedo_derecha','tres_dedos') else 'uno'),
                ('duracion',lambda r:'<3' if float(r['t90_visible'])<3 else '3–<5' if float(r['t90_visible'])<5 else '5–<7' if float(r['t90_visible'])<7 else '≥7')]:
        pos=[r for r in raw if r['registro']=='completo']
        result[k]={value:counts([r for r in pos if fn(r)==value]) for value in sorted(set(map(fn,pos)))}
    a=[r for r in rows if r['extra']]
    result['nuevos']=[{k:r[k] for k in ('id','source','registro','t','t90_visible','error','variante','spatial')} for r in a]
    result['pasa']=result['ambos']['extra']['n']>=5 and all(result[k]['extra']['n']>0 for k in ['original','replica']) and all(
      v['extra']['n']>0 for v in result['tamano'].values()) and all(r['registro']=='completo' and r['error']<.50 for r in a)
    return result

if __name__=='__main__':
    print(json.dumps(report(list(records(sys.argv[1]))),indent=2,allow_nan=False,ensure_ascii=False))
