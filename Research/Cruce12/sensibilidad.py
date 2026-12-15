"""Análisis posterior del efecto de otra codificación, solo en vídeos simulados."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import math
import os
import subprocess
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from Research.Optica11.recompresion import recode
from Research.Cruce12.evaluar import load,require,incorrect,VARIANTS


def inspect(task):
    exe,name,lab,before=task
    path=recode((name,lab['id'],18))
    r=json.loads(subprocess.check_output([exe,path],text=True,env=dict(os.environ,CAPILAR_AUDIT='1')))
    require(r['id']==lab['id'],'Identificador alterado')
    hz,start=float(lab['fps']),float(lab['release'])
    origin=math.ceil(hz*start)/hz
    actual=float(lab['t90'])-(origin-start)
    row=(lab,actual,origin,before,r)
    limit=max(0.15,0.05*before['seconds'])
    delta=r['seconds']-before['seconds'] if r.get('point') else None
    return dict(id=lab['id'],copia=name,referencia=actual,
                error_antes=before['seconds']-actual,fuera=incorrect(row,3),
                aviso=(delta is None or abs(delta)>limit),desplazamiento=delta,margen=limit,
                despues=('cifra' if r.get('point') else 'intervalo' if 'seconds' in r else 'rechazo'),
                fuera_despues=incorrect(row,4) if r.get('point') else None,
                apoyo=before.get('localStatus'))


def counts(items):
    return dict(cifras=len(items),avisos=sum(v['aviso'] for v in items),
                fuera=sum(v['fuera'] for v in items),
                alertas_en_errores=sum(v['aviso'] and v['fuera'] for v in items),
                alertas_en_aciertos=sum(v['aviso'] and not v['fuera'] for v in items),
                pierde_cifra=sum(v['despues']!='cifra' for v in items))


def main():
    root=Path(sys.argv[1]).resolve()
    exe=Path(sys.argv[2]).resolve()
    os.chdir(root)
    require(Path('resultados/confirmacion.json').is_file(),'Evaluar primero la serie completa')
    jobs=[]
    for group in VARIANTS[1:]:
        Path('build',group+'-crf18').mkdir(exist_ok=True)
        labels=load(Path('build',group+'.csv'))
        results=load(Path('entrega',group+'.jsonl'))
        require(len(results)==320 and labels.keys()==results.keys(),'Prueba incompleta')
        jobs.extend((exe,group,labels[k],v) for k,v in results.items()
                    if labels[k]['registro']=='completo' and v.get('point'))
    with ThreadPoolExecutor(max_workers=3) as pool:
        rows=list(pool.map(inspect,jobs))
    report={k:counts([v for v in rows if v['copia']==k]) for k in VARIANTS[1:]}
    report.update(total=counts(rows),escenas_unicas=len(set(v['id'] for v in rows)),casos=rows)
    Path('resultados/sensibilidad.json').write_text(json.dumps(report,sort_keys=True,indent=2,
        ensure_ascii=False,allow_nan=False)+'\n')
    print(report['total'])


if __name__=='__main__':
    main()
