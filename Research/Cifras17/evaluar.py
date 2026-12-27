"""Prueba pareada del T90. Nunca modifica ni vuelve a entrenar el modelo."""
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
from statistics import mean,median
import subprocess
import sys

from scipy.stats import beta

from datos import HERE,require,training,records,reference,outside,visible
from selector import evaluate
from Research.Cobertura.evaluar import MULTIPLE

GENERAL=('prueba','replica','cierre')
MAIN=(*GENERAL,'largas')
CLOSE=('breve','prolongada','reposo')
METHODS=('cruce_y_ajuste','color_repetido')


def check_model(root):
    params=root/'PointSupport.json'
    expected=json.loads((HERE/'resultados/ajuste.json').read_text())['sha256']
    require(hashlib.sha256(params.read_bytes()).hexdigest()==expected,'Modelo distinto del congelado')
    return json.loads(params.read_text())


def checked(root,items,model):
    # Todas las entradas de esta tanda se contrastan antes de mirar la referencia.
    raw=[a['obs'] for a in items if 'seconds' in a['obs']]
    payload=''.join(json.dumps({**{k:v for k,v in r.items() if k!='coords'},
                                'locked':r.get('locked',False)},allow_nan=False)+'\n' for r in raw)
    output=subprocess.run([str(root/'Verificar'),str(root/'PointSupport.json')],
                  input=payload,text=True,capture_output=True,check=True)
    swift=list(map(json.loads,output.stdout.splitlines()))
    require(len(swift)==len(raw),'Faltan respuestas Swift')
    for r,answer in zip(raw,swift):
        v=evaluate(model,r)
        if v is None:
            require(answer is None,'Falsa candidatura Swift')
        else:
            name,score=v
            require(answer and answer['reason']==name and abs(answer['score']-score)<1e-9
                    and answer['proposed']==(score>=model['threshold'][name]),'Diferencia entre motores')
    return len(raw)


def entry(row,model):
    r,l=row['obs'],row['lab']
    v=evaluate(model,r)
    c=r.get('seconds')
    proposal=v[0] if v is not None and v[1]>=model['threshold'][v[0]] else ''
    target=reference(l) if l['registro']=='completo' else None
    ok=target is not None and c is not None and not outside(c,target)
    err=abs(visible(c)-target) if target is not None and c is not None else None
    require((c is None)==('reason' in r),'Lectura ambigua')
    if c is not None:
        require(r['point']==(not r['limits']) and abs(c+r['onset']-r['end'])<1e-6,'Salida inválida')
    return dict(serie=row['origen'],id=l['id'],semilla=int(l['seed']),tipo=l['registro'],familia=l['familia'],
                guante=l['operator']!='sin_guante',varios=l['scene'] in MULTIPLE,luz=l['luz'],brillo=l['brillo'],
                programado=float(l['t90']) if l['registro']!='control' else None,referencia=target,
                lectura=c is not None,punto_antes=r.get('point',False),cruce_interno=c,
                freno=r.get('reason') or '|'.join(r['limits']),via=proposal,
                puntuacion=v[1] if v else None,error_visible=err,en_margen=ok if err is not None else None)


def ci(k,n):
    if n==0:return None
    return [float(beta.ppf(.025,k,n-k+1)) if k else 0.,
            float(beta.ppf(.975,k+1,n-k)) if k<n else 1.]


def accuracy(rows):
    n=len(rows)
    if not n:return dict(n=0,aciertos=0,ic95=None,eam=None,mediana=None)
    ok=sum(r['en_margen'] for r in rows)
    errors=[r['error_visible'] for r in rows]
    return dict(n=n,aciertos=ok,ic95=ci(ok,n),eam=mean(errors),mediana=median(errors))


def report(rows,methods):
    def selected(r):return r['via'] in methods
    complete=[r for r in rows if r['tipo']=='completo']
    result=dict(completos=len(complete),lecturas=sum(r['lectura'] for r in complete))
    for key,fn in [('antes',lambda r:r['punto_antes']),('nuevas',selected),
                   ('despues',lambda r:r['punto_antes'] or selected(r))]:
        result[key]=accuracy([r for r in complete if fn(r)])
    for kind in ('control','corte'):
        sub=[r for r in rows if r['tipo']==kind]
        result[kind]=dict(n=len(sub),lecturas=sum(r['lectura'] for r in sub),
                          puntuales_antes=sum(r['punto_antes'] for r in sub),
                          puntuales_despues=sum(r['punto_antes'] or selected(r) for r in sub))
    return result


def decide(rows,clips):
    candidates={}
    accepted=[]
    for route in METHODS:
        proposed=[r for r in rows if r['via']==route]
        count=len(proposed)
        n=len({r['serie'] for r in proposed})
        bad=sum(not r['en_margen'] for r in proposed)
        other=sum(not r['en_margen'] for r in clips if r['via']==route)
        allow=count>=3 and n>=2 and bad==other==0
        if allow:accepted.append(route)
        candidates[route]=dict(propuestas=count,series=n,fallos=bad,fallos_encuadre=other,apta=allow)
    all_rows=report(rows,accepted)
    general=report([r for r in rows if r['serie'] in GENERAL],accepted)
    def mae(d):return d['despues']['eam']<=d['antes']['eam']+1e-10
    groups={r['serie'] for r in rows if r['via'] in accepted and r['serie'] in GENERAL}
    checks=dict(minimo=all_rows['nuevas']['n']>=10,generales=general['nuevas']['n']>=3 and len(groups)>=2,
                error_general=mae(general),error_total=mae(all_rows),
                controles_y_cortes=all(not r['punto_antes'] and r['via'] not in accepted
                      for r in rows+clips if r['tipo']!='completo'))
    return dict(vias=candidates,criterios=checks,combinacion=accepted,autorizar=all(checks.values()))


def analyze(root):
    m=check_model(root)
    batches={k:list(records(root,k)) for k in (*MAIN,*CLOSE)}
    counts={k:checked(root,v,m) for k,v in batches.items()}
    rows=[entry(row,m) for name in MAIN for row in batches[name]]
    clips=[entry(row,m) for name in CLOSE for row in batches[name]]
    seeds={r['semilla'] for r in rows}
    require(len(seeds)==len(rows)==2800,'Escenas generales repetidas')
    sets=[{r['semilla'] for r in clips if r['serie']==k} for k in CLOSE]
    require(sets[0]==sets[1]==sets[2] and len(sets[0])==120 and seeds.isdisjoint(sets[0]),'Emparejamiento')
    decision=decide(rows,clips)
    active=decision['combinacion'] if decision['autorizar'] else []
    original=[entry(row,m) for row in training()[1] if row['origen'] in ('prueba','replica')]
    general=[r for r in rows if r['serie'] in GENERAL]
    summaries=dict(total=report(rows,active),generales=report(general,active),historico=report(original,active))
    for name in MAIN:
        summaries[name]=report([r for r in rows if r['serie']==name],active)
    for name in CLOSE:
        a=[r for r in clips if r['serie']==name]
        summaries[name]=report(a,active)
        summaries[name+'_rapida']=report([r for r in a if r['tipo']=='completo' and r['programado']<2],active)
    for title,fn in [('guante',lambda r:r['guante']),('descubierto',lambda r:not r['guante']),
                     ('varios',lambda r:r['varios']),('uno',lambda r:not r['varios'])]:
        summaries[title]=report([r for r in general if fn(r)],active)
    for i in range(10):
        summaries[f't{i}']=report([r for r in general if r['tipo']=='completo' and i<=r['programado']<i+1],active)
    for family in ('simple','lognormal','potencia','mixta'):
        summaries[family]=report([r for r in general if r['familia']==family],active)
    for r in rows+clips:r['punto_despues']=r['punto_antes'] or r['via'] in active
    output=dict(decision=decision,paridad_swift=counts,resultados=summaries,
                propuestas={n:report([r for r in rows if r['serie']==n],list(METHODS)) for n in MAIN})
    with (root/'evaluacion.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows+clips)
    (root/'evaluacion.json').write_text(json.dumps(output,indent=2,allow_nan=False)+'\n')
    print(decision)
    for name in ('historico','generales','total',*MAIN):
        d=summaries[name]
        print(name,d['completos'],d['lecturas'],d['antes']['n'],d['despues']['n'],d['nuevas'])
    return output


if __name__=='__main__':analyze(Path(sys.argv[1]))
