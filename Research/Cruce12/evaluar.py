"""Evaluación por escena y por versión. Los motores solo reciben archivos MP4."""
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from Research.Cobertura.evaluar import load, require, compare, center_distance
from Research.Identidad.evaluar import NEIGHBORS, PRESERVED, control_test, point_errors
from Research.Cruce12 import crear,confirmar
from Research.Cruce12.crear import VARIANTS

ADDED='cruce_local_concordante'
REMOVED='cruce_local_discordante'


def predictions(root,version,confirmation=False):
    design=confirmar if confirmation else crear
    total=sum(design.STRATA.values())
    files=[root/'build'/(name+'.csv') for name in VARIANTS]
    files.extend(root/motor/(name+'.jsonl') for motor in ('ref',version) for name in VARIANTS)
    # Evitar el análisis parcial y los resultados visibles solo en una de las calidades.
    for file in files:
        with file.open() as f:
            require(sum(1 for _ in f)==total+(file.suffix=='.csv'),'Lote incompleto '+str(file))
    hashes={str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
    labs=load(files[0])
    require(all(load(p)==labs for p in files[1:3]),'Etiquetas diferentes entre copias')
    require(len(labs)==total and len(set(r['seed'] for r in labs.values()))==total,'Semillas')
    require(Counter(r['estrato'] for r in labs.values())==design.STRATA,'Estratos')
    for g,n in design.STRATA.items():
        require(sum(r['operator']=='sin_guante' and r['estrato']==g for r in labs.values())==n//2,'Operador')
    for task in design.plan():
        lab=labs['%04d'%task[1]]
        require((lab['estrato'],int(lab['seed']),lab['registro'],lab['scene'],lab['operator'])==task[2:7],
                'Cambió el diseño de la serie')
    by_version={}
    for name in VARIANTS:
        a,b=[load(root/m/(name+'.jsonl')) for m in ('ref',version)]
        require(labs.keys()==a.keys()==b.keys(),'ID diferente '+name)
        if version=='entrega' and not confirmation:
            trial=load(root/'primero'/(name+'.jsonl'))
            require(trial.keys()==b.keys(),'Falta la primera versión')
            changed=[k for k in labs if trial[k].get('point')!=b[k].get('point')]
            require(changed==(['0912'] if name=='original-crf26' else []),'Otro cambio '+name)
        rows=[]
        for k,lab in labs.items():
            control=lab['registro']=='control'
            require(control==(lab['expected']=='0')==(not lab['t90']),'Etiqueta '+k)
            fps,release=float(lab['fps']),float(lab['release'])
            onset=math.ceil(fps*release)/fps
            require(abs(onset-release-(1-float(lab['phase']))/fps)<1e-8,'Fase '+k)
            ref=None if control else float(lab['t90'])-(onset-release)
            row=(lab,ref,onset,a[k],b[k])
            verify(row)
            if version=='entrega':
                require(change(row)>=0,'Se retiró una cifra previa')
                if 'localTime' in b[k]:
                    status=('discrepancia_extrema' if b[k]['localConflict'] and b[k]['repeated']>0
                            else ('concordancia_local' if b[k]['localSupport'] else 'apoyo_limitado'))
                    require(b[k]['localStatus']==status,'Estado local incorrecto')
                if not confirmation:
                    expected=trial[k] if k not in changed else a[k]
                    require(all(expected.get(field)==b[k].get(field) for field in
                        ('point','context','limits','seconds','onset','coords','lo','hi')),
                            'Efecto inesperado del aviso '+k)
            rows.append(row)
        by_version[name]=rows
    return by_version,hashes


def verify(row):
    lab,ref,onset,a,b=row
    k=lab['id']
    require(('seconds' in a)==('seconds' in b),'Cambió una lectura o un rechazo '+k)
    if 'seconds' not in a:
        require(a['reason']==b['reason'],'Rechazo diferente '+k)
        return
    for record in [a,b]:
        require(type(record['point']) is bool and record['point']==(not record['limits']),'Tipo de salida '+k)
        require(0<=record['lo']<=record['seconds']<=record['hi']<math.inf,'Rango '+k)
        require(abs(record['end']-record['onset']-record['seconds'])<1e-7,'Reloj '+k)
    require(all(a.get(q)==b.get(q) for q in PRESERVED+('glareVotes','locked','neighbors')),
            'Movimiento, anatomía, ajuste o banda diferente '+k)
    if a['point']==b['point']:
        require(a['context']==b['context'] and a['limits']==b['limits'],'Otro cambio '+k)
    elif b['point']:
        require(b['context']==ADDED and a['context'] in ('resolucion_temporal','color_repetido')
                and set(a['limits'])<={'color_repetido','contraste_desigual'}
                and b['state']=='estable' and b['locked'] and not b['rescued']
                and b['glareVotes']<3 and b['hiddenFraction']<=.10 and b['seconds']>=5
                and b['localSupport'] and not b['localConflict']
                and min(b['freshLeft'],b['freshRight'])>=2
                and max(b['localTime'],b['localSpace'])<=b['localTolerance'],'Cifra sin respaldo '+k)
    else:
        require(b['context']==REMOVED and b['localConflict'] and b['repeated']>0 and
                'discordancia_cruce_local' in b['limits'],'Retirada inesperada '+k)


def show_count(row,idx):
    return row[idx].get('point',False)


def change(row):
    return int(show_count(row,4))-int(show_count(row,3))


def incorrect(row,idx):
    ref=row[1]
    if not show_count(row,idx) or ref is None:
        return False
    c=row[idx]['seconds']
    return max(abs(c-ref),abs(float(format(c,'.2f'))-ref))>max(.15,.05*ref)


def exact(a,b):
    # Binomial bilateral sobre pares discordantes dentro de una sola calidad.
    n=a+b
    return min(1,2*sum(math.comb(n,j) for j in range(min(a,b)+1))/2**n) if n else 1


def paired(rows):
    result=compare(rows)
    for idx,name in [(3,'antes'),(4,'despues')]:
        points=[r for r in rows if show_count(r,idx)]
        result[name]['fuera']=sum(incorrect(r,idx) for r in points)
        result[name]['aviso_rgb']=sum(r[idx].get('glareVotes',0)>=3 for r in points)
        result[name]['sesgo_visible']=sum(float(format(r[idx]['seconds'],'.2f'))-r[1]
                                          for r in points)/len(points) if points else None
        result[name]['max_radios']=max((center_distance(r[0],r[idx]) for r in rows
                                        if 'seconds' in r[idx]),default=None)
    result.update(altas=sum(change(r)>0 for r in rows),bajas=sum(change(r)<0 for r in rows),
                  altas_fuera=sum(change(r)>0 and incorrect(r,4) for r in rows),
                  bajas_dentro=sum(change(r)<0 and not incorrect(r,3) for r in rows))
    return result


def detail(row):
    lab,ref,onset,a,b=row
    return dict(id=lab['id'],escena=lab['scene'],estrato=lab['estrato'],operador=lab['operator'],
                ref=ref,antes=a.get('point'),despues=b.get('point'),contexto_antes=a.get('context'),
                contexto_despues=b.get('context'),tiempo=b.get('seconds'),aviso=b.get('glareVotes',0)>=3,
                error_s=b['seconds']-ref if ref is not None else None,
                fuera=incorrect(row,3) or incorrect(row,4),margen=b.get('localTolerance'),
                verde=b.get('localGreen'),luma=b.get('localLuma'),previo=b.get('early90'),
                pausa=b.get('localHold'),espacial=b.get('localSpace'),temporal=b.get('localTime'))


def summary(rows):
    complete,cuts,negative=[[r for r in rows if r[0]['registro']==tag]
                            for tag in ('completo','corte','control')]
    controls={g:control_test([r for r in negative if r[0]['estrato']==g]) for g in ['control','luz']}
    controls['todos']=control_test(negative)
    controls['cifras']=[sum(show_count(r,idx) for r in negative) for idx in (3,4)]
    controls['casos']=[detail(r) for r in negative if 'seconds' in r[4]]
    groups=dict(completas=complete,recortes=cuts,altas=[r for r in complete if change(r)>0],
                bajas=[r for r in complete if change(r)<0],
                puntuales_comunes=[r for r in complete if show_count(r,3) and show_count(r,4)])
    for label,f in [('guante',lambda r:r[0]['operator']!='sin_guante'),
                    ('sin_guante',lambda r:r[0]['operator']=='sin_guante'),
                    ('general',lambda r:r[0]['estrato']=='general'),
                    ('lateral',lambda r:r[0]['estrato']=='lateral'),
                    ('varios',lambda r:r[0]['scene'] in NEIGHBORS),
                    ('uno',lambda r:r[0]['scene'] not in NEIGHBORS),
                    ('lentas',lambda r:r[1]>=5),('rapidas',lambda r:r[1]<5)]:
        groups[label]=[r for r in complete if f(r)]
    metrics={k:paired(v) for k,v in groups.items()}
    all_complete=metrics['completas']
    return dict(grupos=metrics,controles=controls,
                p_igual_cobertura=exact(all_complete['altas'],all_complete['bajas']),
                cambios=[detail(r) for r in complete if change(r)],
                errores=point_errors(complete),
                nuevos_invalidos=sum(change(r)>0 for r in negative+cuts),
                razones=Counter(v for r in complete for v in r[4].get('limits',[])))


def transitions(data):
    # La misma escena se cuenta una vez por pareja original/copia.
    original=data['original']
    def state(r,i):
        return 'cifra' if show_count(r,i) else ('intervalo' if 'seconds' in r[i] else 'rechazo')
    out={}
    for name in VARIANTS[1:]:
        pairs=[(a,b) for a,b in zip(original,data[name]) if a[0]['registro']=='completo']
        out[name]={}
        for i,key in [(3,'antes'),(4,'despues')]:
            mat=Counter(state(a,i)+'_a_'+state(b,i) for a,b in pairs)
            keep=[(a,b) for a,b in pairs if show_count(a,i) and show_count(b,i)]
            delta=[b[i]['seconds']-a[i]['seconds'] for a,b in keep]
            out[name][key]=dict(pares=mat,ambas_cifras=len(delta),
                desplazamiento=sum(delta)/len(delta) if delta else None,
                cambio_absoluto=sum(map(abs,delta))/len(delta) if delta else None)
    return out


def support(rows):
    def indicators(data):
        return dict(cifras=len(data),fuera=sum(incorrect(r,4) for r in data),
                    dentro=sum(not incorrect(r,4) for r in data))
    valid=[r for r in rows if r[0]['registro']=='completo' and r[4].get('point')]
    return {k:indicators([r for r in valid if r[4].get('localStatus','sin_datos')==k])
            for k in ['concordancia_local','apoyo_limitado','discrepancia_extrema','sin_datos']}


def main():
    root=Path(sys.argv[1]).resolve()
    version=sys.argv[2] if len(sys.argv)>2 else 'primero'
    confirmation='--confirmar' in sys.argv[3:]
    data,hashes=predictions(root,version,confirmation)
    reports={name:summary(rows) for name,rows in data.items()}
    if version=='entrega':
        for name in VARIANTS:
            reports[name]['apoyo_local']=support(data[name])
    all_rows=[r for group in data.values() for r in group if r[0]['registro']=='completo']
    total=paired(all_rows)
    a,b=total['antes'],total['despues']
    criteria=dict(
        cero_nuevos_fp=all(r['controles']['todos']['nuevos']==0 for r in reports.values()),
        cero_cifras_nuevas_invalidas=all(r['nuevos_invalidos']==0 for r in reports.values()),
        cero_altas_fuera=total['altas_fuera']==0,
        errores=b['fuera']<=a['fuera'],precision=b['mae_cifras']<=a['mae_cifras'] and
            b['mae_cifras_visibles']<=a['mae_cifras_visibles'],
        mas_cifras=b['cifras']>a['cifras'])
    # Sin pruebas estadísticas agrupadas por archivo. Las copias no son independientes.
    unique={name:len({r[0]['id'] for r in all_rows if test(r)})
            for name,test in [('con_alta',lambda r:change(r)>0),('con_baja',lambda r:change(r)<0)]}
    result=dict(sha256=hashes,calidades=reports,archivos_completos=total,
                transiciones=transitions(data),escenas=unique,criterios=criteria,cumple=all(criteria.values()))
    dest=root/'resultados'
    dest.mkdir(exist_ok=True)
    output='confirmacion' if confirmation else version
    (dest/(output+'.json')).write_text(json.dumps(result,sort_keys=True,indent=2,
                                          ensure_ascii=False,allow_nan=False)+'\n')
    for name,r in reports.items():
        m=r['grupos']['completas']
        print(name,m['antes']['cifras'],m['despues']['cifras'],m['altas'],m['bajas'],
              m['altas_fuera'],m['bajas_dentro'],r['controles']['todos']['despues'])
    print(criteria)
    require(result['cumple'],'No se cumplen los criterios del plan')


if __name__=='__main__':
    main()
