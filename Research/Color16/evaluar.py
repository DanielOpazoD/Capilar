"""Análisis cerrado de los lotes independientes. No entrena ni recalibra."""
from collections import Counter
from pathlib import Path
import csv
import json
import math
import subprocess
import sys
import numpy as np

from datos import describe,panel,digest,require,score
from modelo import infer,interval,SETS
from series import design
from Research.Cobertura.evaluar import MULTIPLE
from Research.Sesgo13.evaluar import outside

NAMES=('prueba','replica','largas','reflejos')


def ci(diffs):
    if not diffs:return None
    # En las comparaciones se aporta una diferencia por semilla.
    v=np.asarray(diffs)
    samples=np.random.default_rng(160616).choice(v,size=(5000,len(v)),replace=True).mean(axis=1)
    return [float(q) for q in np.quantile(samples,[.025,.975])]


def versions(root):
    meta=json.loads((root/'ajuste.json').read_text())
    models={}
    for name in SETS:
        p=root/'modelos'/(name+'.json')
        require(digest(p)==meta['modelos'][name]['sha256'],'Cambió el modelo')
        models[name]=json.loads(p.read_text())
    return models


def verify_swift(root,pred,model):
    rows=[r for r in pred.values() if 'seconds' in r]
    if not rows:return {}
    payload=''.join(json.dumps({k:s.get(k) for k in ('colorFeatures','seconds','state','lo','hi')})+'\n'
                    for s in rows)
    result=subprocess.run([str(root/'Verificar'),str(root/'modelos/color.json')],
                          input=payload,text=True,check=True,capture_output=True)
    swift=[json.loads(line) for line in result.stdout.splitlines()]
    require(len(swift)==len(rows),'Cantidad de inferencias Swift')
    from types import SimpleNamespace
    outputs={}
    for r,answer in zip(rows,swift):
        d=SimpleNamespace(x=r.get('colorFeatures'),t=r['seconds'],raw=r,stable=r['state']=='estable',base=(r['lo'],r['hi']))
        expected=infer(model,d)
        if answer is None or expected is None:
            require(answer==expected,'Abstención Swift')
        else:
            require(answer.keys()==expected.keys() and answer['light']==expected['light']
                    and all(abs(expected[k]-answer[k])<=1e-9 for k in expected),'Desacuerdo Swift')
        outputs[r['id']]=answer
    return outputs


def band(row):
    return row['lo'],row['hi']


def summary(group):
    if not group:return dict(n=0)
    samples=[r['sample'] for r in group]
    old=describe(samples,[s.base for s in samples])
    new=describe(samples,[band(r) for r in group])
    deltas=[score(band(r),s.ref)-score(s.base,s.ref) for r,s in zip(group,samples)]
    changes=[int(r['dentro'])-int(r['previo']) for r in group]
    require(len({s.seed for s in samples})==len(group),'Se necesita una fila por semilla')
    return dict(n=len(group),anterior=old,modelo=new,calculados=sum(r['calculado'] for r in group),
                avisos=sum(r['aviso'] for r in group),
                rescates=changes.count(1),perdidas=changes.count(-1),
                delta_perdida=float(np.mean(deltas)),ic_perdida=ci(deltas),ic_cobertura=ci(changes))


def evaluate_group(root,name,models):
    samples,lab,pred=panel(root,name)
    calculated=verify_swift(root,pred,models['color'])
    rows=[]
    for s in samples:
        r=s.raw
        output=calculated[r['id']]
        active=bool(output and 'lo' in output)
        l,h=(output['lo'],output['hi']) if active else s.base
        flag=bool(output and output['light'])
        require(0<=l<=s.t<=h,'Intervalo sin cruce')
        if flag:require(l<=s.base[0] and h>=s.base[1],'Se estrechó con alerta')
        rows.append(dict(sample=s,lote=name,id=r['id'],seed=s.seed,curva=s.lab['familia'],
               t90=float(s.lab['t90']),referencia=s.ref,brillo=s.lab['brillo'],luz=s.lab['luz'],
               operador=s.lab['operator'],escena=s.lab['scene'],cifra=r['point'],meseta=r['state'],
               en_margen=not outside(s.t,s.ref) if r['point'] else None,observado=s.t,
               anterior_lo=s.base[0],anterior_hi=s.base[1],previo=s.base[0]<=s.ref<=s.base[1],
               lo=l,hi=h,dentro=l<=s.ref<=h,calculado=active,alerta_disponible=output is not None,aviso=flag))
    counts={'vectores_swift':len(calculated)}
    for kind in ['completo','control','corte']:
        ids=[i for i,a in lab.items() if a['registro']==kind]
        read=[i for i in ids if i in calculated]
        counts[kind]=dict(total=len(ids),lecturas=len(read),cifras=sum(pred[i]['point'] for i in read),
                          avisos=sum(bool(calculated[i] and calculated[i]['light']) for i in read))
    counts['completo']['aciertos']=sum(r['en_margen'] is True for r in rows)
    return rows,counts


def groups(rows):
    subsets={'total':rows,'solo_intervalos':[r for r in rows if not r['cifra']],
             'solo_calculados':[r for r in rows if r['calculado']],
             'puntuales':[r for r in rows if r['cifra']],
             'estable':[r for r in rows if r['sample'].stable],
             'sin_confirmar_o_cambiando':[r for r in rows if not r['sample'].stable],
             'varios':[r for r in rows if r['escena'] in MULTIPLE],
             'uno':[r for r in rows if r['escena'] not in MULTIPLE],
             'guante':[r for r in rows if r['operador']!='sin_guante'],
             'descubierto':[r for r in rows if r['operador']=='sin_guante']}
    for k in ['brillo','curva']:
        for x in sorted(set(r[k] for r in rows)):
            subsets[x]=[r for r in rows if r[k]==x]
    for i in range(10):
        subsets[f't{i}']=[r for r in rows if i<=r['t90']<i+1]
    return {k:summary(v) for k,v in subsets.items()}


def rendimiento(rows):
    """Denominadores de las dos series generales, incluidas las tomas rechazadas."""
    cases=[a for name in ('prueba','replica') for _,_,a in design(name) if a.kind=='completo']
    indexed={r['seed']:r for r in rows}
    seeds={a.seed for a in cases}
    require(len(cases)==len(seeds)==960 and len(indexed)==len(rows) and indexed.keys()<=seeds,
            'Las lecturas generales no coinciden con el diseño')
    def count(group):
        read=[indexed[a.seed] for a in group if a.seed in indexed]
        return dict(total=len(group),lecturas=len(read),cifras=sum(r['cifra'] for r in read),
                    aciertos=sum(r['en_margen'] is True for r in read))
    out={'todas':count(cases)}
    for i in range(10):
        out[f't{i}']=count([a for a in cases if i<=a.duration<i+1])
    for name,yes in [('guante',True),('descubierto',False)]:
        out[name]=count([a for a in cases if (a.operator!='sin_guante')==yes])
    for name,yes in [('varios',True),('uno',False)]:
        out[name]=count([a for a in cases if (a.site in MULTIPLE)==yes])
    for keys in [[f't{i}' for i in range(10)],['guante','descubierto'],['uno','varios']]:
        for key,value in out['todas'].items():
            require(sum(out[k][key] for k in keys)==value,'Recuento incompleto en '+key)
    return out


def compare(pairs):
    subsets={x:[r for r in pairs if r['brillo']==x] for x in ('ninguno','fijo')}
    keys={x:{r['seed'] for r in group} for x,group in subsets.items()}
    both=keys['ninguno']&keys['fijo']
    return dict(ninguno=summary(subsets['ninguno']),fijo=summary(subsets['fijo']),
                solo_limpio=len(keys['ninguno']-both),solo_reflejo=len(keys['fijo']-both),
                ambos=len(both),ninguna=240-len(keys['ninguno']|keys['fijo']),
                compartidos={k:summary([v for v in group if v['seed'] in both]) for k,group in subsets.items()})


def ablation(models,rows):
    samples=[r['sample'] for r in rows]
    # Mismas protecciones, salvo el ensanchamiento del clasificador que se mide aparte.
    def bounds(m,r):
        s=r['sample']
        if not r['alerta_disponible'] or s.raw['state']=='no_alcanzada':return s.base
        a,b=interval(m,s)
        return (a,b) if b<=min(40,2*s.base[1]) else s.base
    return {name:describe(samples,[bounds(m,r) for r in rows]) for name,m in models.items()}


def decide(out):
    g=out['generales']['total']
    fixed,clean=out['pares']['fijo'],out['pares']['ninguno']
    no_spot=out['generales']['ninguno']
    bands=dict(prueba=out['prueba']['total']['modelo']['cobertura']>=.94,
               replica=out['replica']['total']['modelo']['cobertura']>=.94,
               largas=out['largas']['total']['modelo']['cobertura']>=.92,
               mediana=g['modelo']['mediana']<=.90*g['anterior']['mediana'],
               perdida=g['ic_perdida'][1]<0,proteccion=fixed['n']>=30 and fixed['ic_cobertura'][0]>=-.05)
    alert=dict(positivos=fixed['n']>=30 and fixed['avisos']>=.5*fixed['n'],
               negativos=clean['n']>=60 and clean['avisos']<=.05*clean['n'],
               general=no_spot['n']>0 and no_spot['avisos']<=.05*no_spot['n'])
    return dict(rango=all(bands.values()),alerta=all(alert.values()),criterios_rango=bands,criterios_alerta=alert)


def evaluate(root):
    models=versions(root)
    scores,counts={},{}
    for name in NAMES:
        scores[name],counts[name]=evaluate_group(root,name,models)
    rows=scores['prueba']+scores['replica']
    out={key:groups(scores[key]) for key in NAMES[:-1]}
    out.update(generales=groups(rows),pares=compare(scores['reflejos']),
               recuentos=counts,ablacion=ablation(models,rows),rendimiento=rendimiento(rows))
    out['criterios']=decide(out)
    with (root/'evaluacion.csv').open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=[k for k in rows[0] if k!='sample'],extrasaction='ignore')
        writer.writeheader()
        writer.writerows(sum(scores.values(),[]))
    (root/'evaluacion.json').write_text(json.dumps(out,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
    return out


if __name__=='__main__':
    result=evaluate(Path(sys.argv[1]))
    print(result['criterios'])
    for n in ['prueba','replica','generales','largas']:
        a=result[n]['total']
        print(n,a['n'],a['calculados'],a['anterior']['cobertura'],a['modelo']['cobertura'],a['ic_perdida'])
