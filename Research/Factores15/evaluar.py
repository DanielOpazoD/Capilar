"""El motor ya terminó. Ahora se abren las referencias y se emparejan los resultados."""
from collections import Counter, defaultdict
import csv
import json
import math
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from Research.Factores15.escenas import FAMILIES, SEEDS, plan, require
from Research.Sesgo13.evaluar import load, MULTIPLE, outside, visible


def cell(group,a,b,probe):
    hit='seconds' in b
    require(hit!=('reason' in b),'Falta resultado')
    if hit:
        require(b['point']==(not b['limits']) and 0<=b['lo']<=b['seconds']<=b['hi'],'Presentación')
        require(abs(b['seconds']+b['onset']-b['end'])<1e-7,'Tiempo del cruce')
    if probe is not None:
        require(('status' in probe)==(b.get('limits')==['color_repetido']),'Selección de la sonda')
    else:
        probe={}
    point=b.get('point',False)
    offer=probe.get('status')=='propuesta'
    if offer:
        x,y,c=probe['first'],probe['last'],b['seconds']
        require(not point and c>=5 and b['locked'] and b['sparse'] and
                max(abs(x-c),abs(y-c),abs(x-y))<=.05*c,'Propuesta fuera de plan')
    kind=a['registro']
    fps,release=float(a['fps']),float(a['release'])
    start=math.ceil(fps*release)/fps
    require(abs(start-release-(1-float(a['phase']))/fps)<1e-8,'Desfase de cámara')
    truth=float(a['t90']) if kind!='control' else None
    ref=truth-(start-release) if truth else None
    if truth:
        require((kind=='corte')==(float(a['grabado'])<truth),'Final prematuro')
    check=kind=='completo' and (point or offer)
    return dict(lote=group,id=a['id'],semilla=int(a['seed']),variante=a['variante'],
                tipo=kind,curva=a['familia'],t90=truth,referencia=ref,retirada=start,
                escena=a['scene'],vecinos=a['scene'] in MULTIPLE,operador=a['operator'],
                luz=a['luz'],brillo=a['brillo'],calidad=a['calidad'],ruido=float(a['ruido']),
                retencion=float(a.get('retencion',0)),copias=int(a.get('copias',0)),fps=int(fps),
                lectura=hit,puntual=point,segundos=visible(b['seconds']) if point else None,
                inferior=b.get('lo'),superior=b.get('hi'),causa=b.get('reason','') or ' | '.join(b['limits']),
                inicio=b.get('onset'),cruce=b.get('end'),sonda=probe.get('status'),propuesta=offer,
                primero=probe.get('first'),ultimo=probe.get('last'),
                valor_prueba=visible(b['seconds']) if offer else None,
                error=visible(b['seconds'])-ref if check else None,
                fuera=outside(b['seconds'],ref) if check else None,
                fuera_continuo=outside(b['seconds'],truth) if check else None)


def read(root,name):
    labels=load(root/'build'/(name+'.csv'))
    predictions=load(root/'base'/(name+'.jsonl'))
    checks=json.loads((root/'test'/(name+'.json')).read_text())
    tasks=plan(name)
    require(len(labels)==len(tasks) and labels.keys()==predictions.keys(),'Lote incompleto')
    require(checks.keys()=={k for k,x in predictions.items() if x.get('limits')==['color_repetido']},'Sonda incompleta')
    rows=[]
    raw=defaultdict(set)
    for _,i,a in tasks:
        k=f'{i:04d}'
        lab=labels[k]
        require(int(lab['seed'])==a.seed and lab['variante']==a.variant and
                lab['registro']==a.kind and lab['scene']==a.site and lab['operator']==a.operator
                and lab['familia']==a.family and float(lab['t90'] or 0)==a.duration
                and lab['calidad']=='crf'+str(a.crf) and lab['brillo']==a.spot
                and float(lab.get('retencion',0))==a.repeat and int(lab.get('bits',8))==a.bits,
                'La referencia no coincide con el diseño '+name+'/'+k)
        require(len(lab['sha_rgb'])==64,'Huella')
        if a.variant.startswith('crf'):
            raw[a.seed,a.noise,a.spot].add(lab['sha_rgb'])
        if name=='pares' and a.variant in ('base','compresion'):
            raw[a.seed].add(lab['sha_rgb'])
        rows.append(cell(name,lab,predictions[k],checks.get(k,{})))
    require(all(len(hashes)==1 for hashes in raw.values()),'Diferencia antes de la compresión')
    require(len(raw)=={'pares':40,'cruces':128}.get(name,0),'Faltan pares')
    return rows


def metrics(rows,probe=False):
    complete=[r for r in rows if r['tipo']=='completo']
    negatives=[r for r in rows if r['tipo']=='control']
    cuts=[r for r in rows if r['tipo']=='corte']
    def point(r):return r['puntual'] or (probe and r['propuesta'])
    figures=[r for r in complete if point(r)]
    bands=[r for r in complete if r['lectura'] and not point(r)]
    return dict(bases=len({r['semilla'] for r in rows}),total=len(rows),completos=len(complete),
                lecturas=len(figures)+len(bands),puntuales=len(figures),intervalos=len(bands),
                rechazos=sum(not r['lectura'] for r in complete),
                intervalos_contienen=sum(r['inferior']<=r['referencia']<=r['superior'] for r in bands),
                aciertos=sum(not r['fuera'] for r in figures),errores=sum(r['fuera'] for r in figures),
                errores_continuo=sum(r['fuera_continuo'] for r in figures),
                eam=mean(abs(r['error']) for r in figures) if figures else None,
                sesgo=mean(r['error'] for r in figures) if figures else None,
                controles=len(negatives),fp=sum(r['lectura'] for r in negatives),
                fp_puntuales=sum(point(r) for r in negatives),
                cortes=len(cuts),cortes_con_cifra=sum(point(r) for r in cuts),
                cortes_con_intervalo=sum(r['lectura'] and not point(r) for r in cuts))


def summary(rows):
    m=metrics(rows)
    checks=[r for r in rows if r['propuesta']]
    return dict(app=m,experimental=metrics(rows,True),propuestas=len(checks),
                errores_nuevos=sum(r['tipo']!='completo' or r['fuera'] for r in checks),
                causas_sonda=Counter(r['sonda'] for r in rows if r['sonda']))


def groups(rows):
    result={}
    for label in ('curva','calidad','brillo','luz','vecinos','retencion'):
        result[label]={str(v):metrics([r for r in rows if r[label]==v]) for v in sorted({r[label] for r in rows})}
    result['tiempo']={str(i):metrics([r for r in rows if r['tipo']=='completo' and i<=r['t90']<i+1]) for i in range(10)}
    result['guante']={str(g):metrics([r for r in rows if (r['operador']!='sin_guante')==g]) for g in (True,False)}
    return result


def paired(rows,base):
    groups=defaultdict(dict)
    for r in rows:
        groups[r['variante']][r['semilla']]=r
    original=groups[base]
    result={}
    for name,group in sorted(groups.items()):
        require(group.keys()==original.keys(),'Pares incompletos')
        plus=minus=0
        for seed,v in group.items():
            ref=original[seed]
            require(all(v[k]==ref[k] for k in ('referencia','retirada','operador','escena','curva','fps')),'Cambio en el par')
            plus+=v['puntual'] and not ref['puntual']
            minus+=ref['puntual'] and not v['puntual']
        result[name]=dict(metrics(list(group.values())),ganadas=plus,perdidas=minus)
    return result


def evaluate(root):
    sets={name:read(root,name) for name in SEEDS}
    allrows=sum(sets.values(),[])
    seeds=Counter(r['semilla'] for r in allrows)
    for x in allrows:
        require(seeds[x['semilla']]=={'pares':10,'cruces':11}.get(x['lote'],1),'Fuga por semilla')
    require(len(allrows)==3152 and len(seeds)==2472,'Tamaño incorrecto')
    general=sets['prueba']+sets['replica']
    long=sets['largas']+sets['largas2']
    out={k:summary(v) for k,v in dict(sets,general=general,lentas=long).items()}
    for name,data in [('general',general),('lentas',long)]:
        out[name]['grupos']=groups(data)
    out['pares']['variantes']=paired(sets['pares'],'base')
    out['cruces']['variantes']=paired(sets['cruces'],'crf8_ruido0_ninguno')
    n=sum(r['propuesta'] for r in general+long)
    gates=dict(minimo=n>=14,replicacion=all(out[k]['propuestas']>0 for k in ('prueba','replica','largas','largas2')),
               errores=all(out[k]['errores_nuevos']==0 for k in SEEDS),
               media=all(out[k]['app']['eam'] is not None and out[k]['experimental']['eam']<=out[k]['app']['eam']
                         for k in ('general','lentas')))
    out['decision']=dict(criterios=gates,propuestas_independientes=n,
                         estado='revisar integración' if all(gates.values()) else 'solo laboratorio')
    (root/'resumen.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
    with (root/'casos.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=allrows[0])
        writer.writeheader()
        writer.writerows(allrows)
    return out


if __name__=='__main__':
    results=evaluate(Path(sys.argv[1]))
    for group in ('general','lentas','decision'):
        print(group,results[group].get('app',results[group]))
