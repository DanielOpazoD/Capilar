"""Confirmación separada, sin actualizar los pesos ni descartar escenas fallidas."""
import csv
import json
from pathlib import Path
import sys

from confirmacion import NEW,new_design,separate
from datos import require,records,training
from evaluar import MAIN,GENERAL,CLOSE,METHODS,ci,entry,report,checked,check_model,MULTIPLE


def subsets(rows,methods):
    first=[r for r in rows if r['serie'] in MAIN]
    second=[r for r in rows if r['serie'] in ('campo_a','campo_b','lenta')]
    general=[r for r in first+second if r['serie'] not in ('largas','lenta')]
    groups={'inicial':first,'confirmacion':second,'todas':first+second,'generales':general,
            'generales_iniciales':[r for r in first if r['serie']!='largas'],
            'generales_confirmacion':[r for r in second if r['serie']!='lenta'],
            'ambas_largas':[r for r in first+second if r['serie'] in ('largas','lenta')]}
    for k in (*MAIN,*NEW,*CLOSE):
        groups[k]=[r for r in rows if r['serie']==k]
        if k in CLOSE:groups[k+'_rapidas']=[r for r in groups[k] if r['tipo']=='completo' and r['programado']<2]
    for k in ['guante','varios']:
        for flag in [True,False]:
            groups[k if flag else 'sin_'+k]=[r for r in general if r[k]==flag]
    for i in range(10):
        groups[f't{i}']=[r for r in general if r['tipo']=='completo' and i<=r['programado']<i+1]
    return {k:report(v,methods) for k,v in groups.items()}


def policy(rows):
    # Las series de encuadre y cámara fija solo pueden vetar una vía.
    scored=[r for r in rows if r['serie'] not in (*CLOSE,'guia')]
    details={}
    eligible=[]
    for method in METHODS:
        proposed=[r for r in scored if r['via']==method]
        veto=[r for r in rows if r['via']==method and not r['en_margen']]
        groups={r['serie'] for r in proposed}
        n=len(proposed)
        hits=sum(bool(r['en_margen']) for r in proposed)
        repeated=bool(groups.intersection(MAIN) and groups.intersection(NEW))
        if n>=3 and len(groups)>=2 and repeated and not veto:eligible.append(method)
        details[method]=dict(n=n,aciertos=hits,ic95=ci(hits,n),vetos=len(veto),series=sorted(groups),
                             replicada=repeated,admitida=method in eligible)
    s=subsets(rows,eligible)
    general={r['serie'] for r in scored if r['serie'] not in ('largas','lenta') and r['via'] in eligible}
    def gain(k):return s[k]['nuevas']['n']
    def mae(k):return s[k]['despues']['eam']<=s[k]['antes']['eam']+1e-10
    two=(gain('generales_confirmacion')>=3 and {'campo_a','campo_b'}<=general)
    five=(gain('generales')>=6 and len(general)>=3 and gain('generales_iniciales')>0
          and gain('generales_confirmacion')>0)
    negatives=[r for r in rows if r['tipo']!='completo']
    absolute=all(not r['punto_antes'] and r['via'] not in eligible for r in negatives)
    no_false=all(r['via'] not in eligible for r in negatives)
    criteria=dict(inicial=gain('inicial')>=10,confirmacion=gain('confirmacion')>=10,
                  aumento_general=two or five,error_general=mae('generales'),error_total=mae('todas'),
                  controles_y_cortes=no_false)
    for k in (*MAIN,*NEW,*CLOSE):
        a,b=s[k]['antes'],s[k]['despues']
        require(a['n']*b['aciertos']>=a['aciertos']*b['n'],'Empeoró la precisión')
    # El panel voluntario tiene un ámbito más restringido que la cifra principal.
    slow=[{**r,'via':r['via'] if 5<=(r['cruce_interno'] or 0)<=10 else ''} for r in rows]
    sub=subsets(slow,eligible)
    long_ok=(no_false and sub['ambas_largas']['nuevas']['n']>=10 and
             all(sub[k]['nuevas']['n']>=3 for k in ('largas','lenta')) and
             sub['ambas_largas']['despues']['eam']<=sub['ambas_largas']['antes']['eam'])
    mode='principal' if all(criteria.values()) else 'comparacion' if long_ok else 'externo'
    decision=dict(modo=mode,vias=details,criterios=criteria,comparacion_larga=long_ok,
                  cero_puntos_absolutos=absolute)
    return decision,s,sub


def main(root):
    separate()
    model=check_model(root)
    counts={}
    allrows=[]
    for k in (*MAIN,*NEW,*CLOSE):
        batch=list(records(root,k))
        if k in NEW:
            design=new_design(k)
            require(len(design)==len(batch),'Tamaño de confirmación')
            for (_,i,a),row in zip(design,batch):
                lab=row['lab']
                require(lab['id']==f'{i:04d}' and int(lab['seed'])==a.seed and lab['registro']==a.kind
                  and a.duration==float(lab['t90'] or 0) and a.operator==lab['operator'] and lab['scene']==a.site
                  and a.light==lab['luz'] and a.spot==lab['brillo'],'Escena imprevista')
        counts[k]=checked(root,batch,model)
        allrows.extend(entry(row,model) for row in batch)
    decision,combined,slow=policy(allrows)
    methods=[k for k,d in decision['vias'].items() if d['admitida']]
    mode=decision['modo']
    active=methods if mode=='principal' else []
    results=subsets(allrows,active)
    history=[entry(row,model) for row in training()[1] if row['origen'] in ('prueba','replica')]
    results['historico']=report(history,active)
    for r in allrows:
        r['punto_despues']=r['punto_antes'] or r['via'] in active
        r['comparacion']=mode=='comparacion' and r['via'] in methods and 5<=r['cruce_interno']<=10
    with (root/'confirmacion.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=allrows[0])
        w.writeheader()
        w.writerows(allrows)
    out=dict(decision=decision,paridad_swift=counts,resultados=results,
             combinacion=combined,comparacion_larga=slow,
             propuestas=subsets(allrows,METHODS))
    (root/'confirmacion.json').write_text(json.dumps(out,indent=2,allow_nan=False)+'\n')
    (root/'PointPolicy.json').write_text(json.dumps(dict(mode=mode,methods=methods),sort_keys=True)+'\n')
    print(decision)
    for k in ('historico','generales','ambas_largas','todas','guia'):
        d=results[k]
        print(k,d['completos'],d['lecturas'],d['antes']['n'],d['despues']['n'],d['nuevas'])
    return out


if __name__=='__main__':main(Path(sys.argv[1]))
