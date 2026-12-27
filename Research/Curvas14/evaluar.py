"""Evaluación pareada posterior al análisis. El motor nunca recibe las etiquetas."""
from collections import Counter
from pathlib import Path
from statistics import mean
import hashlib
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from Research.Curvas14.escenas import plan, SEEDS
from Research.Sesgo13.evaluar import load, require, record, visible, MULTIPLE

CURVE = {'curveFamily','curveTime','curveRMS','curveTail','curveStatus','curveSimple','curveModels'}
NEW = CURVE | {'lightConflict'}


def metrics(rows, key):
    chosen=[r for r in rows if r[key]]
    hit=[r for r in rows if r['lectura']]
    errors=[visible(r['valor'])-r['referencia'] for r in chosen]
    bad=sum(r['fuera'] for r in chosen)
    return dict(completas=len(rows),lecturas=len(hit),cifras=len(chosen),en_margen=len(chosen)-bad,
                fuera=bad,intervalos=len(hit)-len(chosen),rechazos=len(rows)-len(hit),
                eam=mean(map(abs,errors)) if errors else None,sesgo=mean(errors) if errors else None)


def compare(rows):
    return {key:metrics(rows,key) for key in ('antes','ampliacion','proteccion','ambas')}


def check_pair(old,new):
    require(old=={k:v for k,v in new.items() if k not in NEW},'Decisión o traza modificada '+old['id'])
    if 'seconds' not in old:
        require(old==new and 'reason' in old,'Rechazo modificado')
        return
    require(old['point']==(not old['limits']),'Presentación')
    if set(new)&CURVE:
        require(CURVE<=new.keys() and old['limits']==['cruce_y_ajuste'] and old['locked']
                and old['state']=='estable' and old['glareVotes']<3 and not old['rescued']
                and old['spatial']=='sin_patron' and old['follow']=='sin_patron','Candidato sin soporte')
        if new['curveStatus']=='apoyo_experimental':
            require(new['curveRMS']<=min(.01,.75*new['curveSimple']) and new['curveTail']<=.01
                    and old['optical']<=.015 and abs(new['curveTime']-old['seconds'])<=max(.075,.025*old['seconds']),
                    'Propuesta no respaldada')
    if new.get('lightConflict'):
        m=max(.15,.05*old['seconds'])
        require(old['optical']>.015 and old['seconds']-old['localGreen']>.5*m and
                old['seconds']-min(old['localLuma'],old['early90'])>m,'Alerta incoherente')


def cell(k,l,a,b):
    check_pair(a,b)
    hit='seconds' in a
    point=a.get('point',False)
    added=b.get('curveStatus')=='apoyo_experimental'
    removed=point and b.get('lightConflict',False)
    positive=l['registro']=='completo'
    rec=record(l,b) if hit and positive else None
    return dict(id=k,alerta_luz=b.get('lightConflict',False),canales='localGreen' in b,tipo=l['registro'],familia=l['familia'],archivo=l['calidad'],
                escena=l['scene'],operador=l['operator'],luz=l['luz'],
                t90=float(l['t90']) if l['t90'] else None,referencia=rec['referencia'] if rec else None,
                lectura=hit,antes=point,ampliacion=point or added,proteccion=point and not removed,
                ambas=added or (point and not removed),alta=added,baja=removed,
                fuera=rec['salida_anterior'] if rec else None,valor=b.get('seconds'),
                familia_ajuste=b.get('curveFamily'),propuesta=b.get('curveStatus'))


def analyze(name,rows):
    full=[x for x in rows if x['tipo']=='completo']
    negative=[x for x in rows if x['tipo']=='control']
    cuts=[x for x in rows if x['tipo']=='corte']
    changes=[x for x in rows if x['alta'] or x['baja']]
    groups={name:[x for x in full if x['familia']==name] for name in ('simple','potencia','mixta')}
    groups.update({f'{i}–<{i+1} s':[x for x in full if i<=x['t90']<i+1] for i in range(10)})
    groups['0,5–<1 s']=groups.pop('0–<1 s')
    groups['guante']=[x for x in full if x['operador']!='sin_guante']
    groups['sin_guante']=[x for x in full if x['operador']=='sin_guante']
    groups['vecinos']=[x for x in full if x['escena'] in MULTIPLE]
    groups['sin_vecinos']=[x for x in full if x['escena'] not in MULTIPLE]
    for key in ('archivo','luz'):
        for v in sorted({x[key] for x in full}):
            groups[v]=[x for x in full if x[key]==v]
    out=compare(full)
    for v in out:
        out[v].update(controles=len(negative),fp=sum(x['lectura'] for x in negative),
                      fp_cifra=sum(x[v] for x in negative),cortes=len(cuts),
                      cortes_cifra=sum(x[v] for x in cuts))
    result=dict(serie=name,globales=out,
        luz_por_registro={tag:dict(total=len(part),con_canales=sum(r['canales'] for r in part),
                       alertas=sum(r['alerta_luz'] for r in part)) for tag,part in
                       [('completas',full),('controles',negative),('cortes',cuts)]},
        errores_base=[r for r in full if r['antes'] and r['fuera']],
        grupos={k:compare(v) for k,v in groups.items() if v},transiciones=changes,
        revisadas=dict(Counter(x['propuesta'] for x in rows if x['propuesta'])),
        fp=[x['id'] for x in negative if x['lectura']],
        altas_correctas=sum(r['alta'] and r['fuera'] is False for r in changes),
        errores_nuevos=sum(r['alta'] and r['fuera'] is not False for r in changes),
        bajas_correctas=sum(r['baja'] and r['fuera'] is False for r in changes),
        errores_retirados=sum(r['baja'] and r['fuera'] is True for r in changes))
    return result


def evaluate(root,name):
    paths=[root/'build'/f'{name}.csv',root/'base'/f'{name}.jsonl',root/'test'/f'{name}.jsonl']
    labels,old,new=map(load,paths)
    require(labels.keys()==old.keys()==new.keys(),'No coinciden los archivos')
    if name in SEEDS:
        tasks=plan(name)
        require(len(tasks)==len(labels),'Tamaño')
        for i,task in enumerate(tasks):
            l=labels[f'{i:04d}']
            require((l['estrato'],int(l['seed']),l['registro'],l['scene'],l['operator'],
                     l['luz'],l['familia'],l['calidad'])==task[2:10] and
                    (float(l['t90']) if l['t90'] else None)==task[10] and float(l['grabado'])==task[11],
                    'Escena diferente del plan')
        require(len({l['seed'] for l in labels.values()})==len(tasks),'Semillas')
    rows=[cell(k,l,old[k],new[k]) for k,l in labels.items()]
    result=analyze(name,rows)
    result['sha256']={str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    return rows,result


def save(root,result):
    dest=root/'resultados'
    dest.mkdir(exist_ok=True)
    g=result['serie']
    (dest/(g+'.json')).write_text(json.dumps(result,ensure_ascii=False,sort_keys=True,
                                           indent=2,allow_nan=False)+'\n')
    a=result['globales']['antes']
    print(g,a['completas'],a['cifras'],a['fuera'],'FP',a['fp'],'altas/errores',
          result['altas_correctas'],result['errores_nuevos'],'retiradas/correctas',
          result['errores_retirados'],result['bajas_correctas'],result['revisadas'])


if __name__=='__main__':
    root=Path(sys.argv[1])
    series=sys.argv[2:]
    combined=[]
    fresh=[]
    seeds=set()
    for name in series:
        rows,res=evaluate(root,name)
        save(root,res)
        if name in SEEDS:
            keys={row[3] for row in plan(name)}
            require(not seeds.intersection(keys),'Semillas repetidas entre las series')
            seeds.update(keys)
            fresh.extend(dict(r,id=name+'-'+r['id']) for r in rows)
        if name in ('duracion','formas'):
            rows=[dict(r,id=name+'-'+r['id']) for r in rows]
            combined.extend([r for r in rows if 3<=r['t90']<=6])
    if len(fresh)==2400:
        save(root,analyze('nuevas',fresh))
    if len(combined)==768:
        save(root,analyze('pareadas',combined))
