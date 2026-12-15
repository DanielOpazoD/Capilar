"""Evaluación por vídeo. Solo se abren lotes con las tres predicciones completas."""
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from Research.Cobertura.evaluar import load, require, center_distance, compare
from Research.Identidad.evaluar import NEIGHBORS, PRESERVED, control_test, point_errors


def predictions(root, group):
    files = [root/'build'/(group+'.csv')]+[
        root/k/(group+'.jsonl') for k in ('antes','nuevo','final')]
    for path in files[1:]:
        with path.open() as stream:
            require(sum(1 for _ in stream)==1600,'Faltan vídeos en '+str(path))
    labels, before, first, final = map(load,files)
    require(labels.keys()==before.keys()==first.keys()==final.keys(),'IDs desparejados')
    require(len({r['seed'] for r in labels.values()})==1600,'Semilla repetida')
    groups=Counter(r['estrato'] for r in labels.values())
    require(groups==dict(general=480,lateral=240,corte=80,control=400,luz=400),'Tamaños')
    for group,n in groups.items():
        require(sum(r['operator']=='sin_guante' and r['estrato']==group
                    for r in labels.values())==n//2,'Distribución de operadores')
    rows=[]
    for k,lab in labels.items():
        fps,release = float(lab['fps']),float(lab['release'])
        onset=math.ceil(release*fps)/fps
        require(abs((onset-release)-(1-float(lab['phase']))/fps)<1e-8,'Fase '+k)
        control=lab['registro']=='control'
        require(control==(lab['expected']=='0')==(not lab['t90']),'Etiqueta '+k)
        ref=None if control else float(lab['t90'])-(onset-release)
        a,b,c=before[k],first[k],final[k]
        for v in (a,b,c):
            require(('seconds' in v)!=('reason' in v),'Salida inválida '+k)
            if 'seconds' not in v:
                continue
            require(v['point']==(not v['limits']) and type(v['point']) is bool,'Presentación '+k)
            require(0<=v['lo']<=v['seconds']<=v['hi']<math.inf,'Rango '+k)
            require(abs(v['end']-v['onset']-v['seconds'])<1e-7 and len(v['coords'])>1,'Reloj '+k)
            require('seconds' in a,'Rechazo reactivado '+k)
            require(all(a.get(q)==v.get(q) for q in PRESERVED),'Medición alterada '+k)
            if v['point'] and not a['point']:
                require(a['limits']==['contraste_desigual'] and a['context']=='resolucion_temporal'
                        and a['state']=='estable' and v['context']=='bloques_concordantes'
                        and v['locked'] and not v['rescued'] and not v['sparse']
                        and v['seconds']>=5 and v['hiddenFraction']<=.10
                        and v['timeCost']<=v['allowance'],'Alta imprevista '+k)
        if 'posible_reflejo_rgb' in c.get('limits',[]):
            require('seconds' in a and 'seconds' not in b and not c['point'],'Aviso inesperado '+k)
        rows.append((lab,ref,onset,a,b,c))
    hashes={k:hashlib.sha256(file.read_bytes()).hexdigest()
            for k,file in zip(('etiquetas','referencia','primero','final'),files)}
    return rows,hashes


def summary(data, index):
    rows=[(*r[:4],r[index]) for r in data]
    def subset(name):
        return [r for r in rows if r[0]['registro']==name]
    complete,cuts,negative=map(subset,['completo','corte','control'])
    require((len(complete),len(cuts),len(negative))==(720,80,800),'Clases')
    def promoted(row):
        return row[4].get('point',False) and not row[3].get('point',False)
    def multiple(row):
        return row[0]['scene'] in NEIGHBORS
    def stratum(block,name):
        return [r for r in block if r[0]['estrato']==name]
    def slow(block):
        return [r for r in block if r[1]>=5]
    added=[r for r in complete if promoted(r)]
    dropped=[r for r in rows if 'seconds' in r[3] and 'seconds' not in r[4]]
    warnings=[r for r in rows if 'posible_reflejo_rgb' in r[4].get('limits',[])]
    groups=dict(completas=complete,lentas=slow(complete),nuevas=added,
                rapidas=[r for r in complete if r[1]<5],recortes=cuts,
                varios=[r for r in complete if multiple(r)],solo=[r for r in complete if not multiple(r)])
    for name in ('general','lateral'):
        groups[name]=stratum(complete,name)
        groups[name+'_lentas']=slow(groups[name])
        groups[name+'_nuevas']=stratum(added,name)
    for name,glove in [('guante',True),('sin_guante',False)]:
        cases=[r for r in complete if (r[0]['operator']!='sin_guante')==glove]
        groups[name]=cases
        groups[name+'_lentas']=slow(cases)
        groups[name+'_nuevas']=[r for r in cases if promoted(r)]
    for q in ['minima_compresion','alta','habitual']:
        groups[q]=[r for r in complete if r[0]['calidad']==q]
    require(len(groups['lentas'])==480 and len(groups['general_lentas'])==240,'Estratos de tiempo')
    stats={k:compare(v) for k,v in groups.items()}
    for name,block in groups.items():
        for j,key in [(3,'antes'),(4,'despues')]:
            distances=[center_distance(r[0],r[j]) for r in block if 'seconds' in r[j]]
            stats[name][key].update(max_radios=max(distances,default=None),
                fuera_sitio=sum(x>1 for x in distances),
                fuera_visible=sum(abs(float(format(r[j]['seconds'],'.2f'))-r[1])>max(.15,.05*r[1])
                                  for r in block if r[j].get('point')))
    controls={'todos':control_test(negative),'habituales':control_test(stratum(negative,'control')),
              'luz':control_test(stratum(negative,'luz')),
              'varios':control_test([r for r in negative if multiple(r)])}
    def detail(r):
        lab,t,_,a,b=r
        return dict(id=lab['id'],grupo=lab['estrato'],escena=lab['scene'],operador=lab['operator'],
                    punto_antes=a.get('point'),punto_despues=b.get('point'),
                    motivo=b.get('context',b.get('reason')),riesgo_s=b.get('timeCost'),
                    error_s=a['seconds']-t if t is not None else None)
    def gain(name):
        x=stats[name]
        return x['despues']['cifras']>x['antes']['cifras']
    def accurate(name):
        x=stats[name]
        return all(x['despues'][q]<=x['antes'][q] for q in ['mae_cifras','mae_cifras_visibles'])
    gates=dict(mas_cifras=gain('completas'),mas_lentas=gain('lentas'),
               precision=accurate('completas'),precision_lentas=accurate('lentas'),
               sin_nuevas_fuera_margen=not point_errors(added),
               sin_nuevo_fp=controls['todos']['nuevos']==0,
               sin_altas_invalidas=not any(promoted(r) for r in negative+cuts),
               sin_perder_completas=not any(r[0]['registro']=='completo' for r in dropped),
               sin_perder_cifras=not any(r[3].get('point') and not r[4].get('point') for r in rows),
               sitio=all(stats[n]['despues']['fuera_sitio']==0 for n in ('completas','recortes')))
    return dict(grupos=stats,controles=controls,altas=list(map(detail,added)),
                retiradas=list(map(detail,dropped)),avisos=list(map(detail,warnings)),
                errores=point_errors(complete),criterios=gates,cumple=all(gates.values()),
                positivos_controles=[detail(r) for r in negative if 'seconds' in r[4]],
                limites_lentas=Counter(q for x in slow(complete) for q in x[4].get('limits',[])),
                rechazos_lentas=Counter(r[4]['reason'] for r in slow(complete) if 'reason' in r[4]))


if __name__=='__main__':
    root=Path(sys.argv[1]).resolve()
    group=sys.argv[2]
    rows,hashes=predictions(root,group)
    reports=dict(sha256=hashes,primero=summary(rows,4),final=summary(rows,5))
    dest=root/'resultados'
    dest.mkdir(exist_ok=True)
    (dest/(group+'.json')).write_text(json.dumps(reports,sort_keys=True,indent=2,
        ensure_ascii=False,allow_nan=False)+'\n')
    for key in ('primero','final'):
        print(key,reports[key]['criterios'],reports[key]['controles']['todos'])
    require(reports['final']['cumple'],'El candidato no supera los criterios del lote')
