"""Informe de las comprobaciones externas al lote general."""
from collections import defaultdict
from pathlib import Path
import json
import csv
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from Research.Factores15.evaluar import SEEDS, cell, load, require, metrics
from Research.Factores15.contrastes import lights, replays


def extra(root,tasks):
    name=tasks[0][0]
    labels=load(root/'build'/(name+'.csv'))
    scores=load(root/'base'/(name+'.jsonl'))
    clock=json.loads((root/(name+'.reloj.json')).read_text())
    require(len(tasks)==len(labels) and labels.keys()==scores.keys()==clock.keys(),'Segunda serie incompleta')
    result=[]
    for _,i,x in tasks:
        k=f'{i:04d}'
        v,b=labels[k],scores[k]
        require(x.seed==int(v['seed']) and x.variant==v['variante'] and x.kind==v['registro']
                and x.spot==v['brillo'] and x.no_operator==(v['operador_visible']=='0'),'Escena modificada')
        row=cell(name,v,b,None)
        if name=='luces' and x.no_operator:
            row.update(operador='ausente',retirada=None)
        if name=='repeticion':
            source,j,_=x.variant.split('_')
            path=root/'build'
            old=load(path/(source+'.csv'))[j]
            if float(old['retencion'])==x.repeat:
                require((path/name/(k+'.mp4')).read_bytes()==(path/source/(j+'.mp4')).read_bytes(),
                        'La recreación del original no es idéntica')
        row['espera']=clock[k]['espera']
        row['error_inicio']=row['error_cruce']=row['tras_exposicion']=None
        if row['tipo']=='completo' and row['lectura']:
            row.update(error_inicio=b['onset']-row['retirada'],
                       error_cruce=b['end']-float(v['release'])-x.duration,
                       tras_exposicion=b['end']-clock[k]['siguiente'])
        result.append(row)
    return result


def summarize(root):
    light,repeated=extra(root,lights()),extra(root,replays(root))
    with (root/'contrastes.csv').open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=light[0])
        writer.writeheader()
        writer.writerows(light+repeated)
    original={int(r['semilla']) for r in csv.DictReader((root/'casos.csv').open())}
    require(not original.intersection(r['semilla'] for r in light),'Semilla de luz usada')
    conditions=defaultdict(dict)
    for row in light:
        conditions[row['variante']][row['semilla']]=row
    require(len(conditions)==9 and all(len(v)==64 for v in conditions.values()),'Diseño de luz')
    cells={}
    for name,rows in conditions.items():
        reference=conditions[name.rsplit('_',1)[0]+'_ninguno']
        require(reference.keys()==rows.keys(),'Semillas dispares')
        cells[name]=dict(metrics(list(rows.values())),
                         nuevas_lecturas=sum(v['lectura'] and not reference[k]['lectura'] for k,v in rows.items()),
                         perdidas=sum(not v['lectura'] and reference[k]['lectura'] for k,v in rows.items()))
    variants={str(t):metrics([r for r in repeated if r['retencion']==t]) for t in (0,.12,.4)}
    count=frames=exposures=0
    error=0
    for name in [*SEEDS,'luces','repeticion']:
        data=json.loads((root/(name+'.reloj.json')).read_text())
        require(data.keys()==load(root/'build'/(name+'.csv')).keys(),'Reloj incompleto')
        count+=len(data)
        frames+=sum(r['cuadros'] for r in data.values())
        exposures+=sum(r['exposiciones'] for r in data.values())
        error=max(error,max(r['error_pts'] for r in data.values()))
    report=dict(luces=cells,repeticion=variants,
                reloj=dict(videos=count,cuadros=frames,exposiciones=exposures,
                           copias=frames-exposures,error_maximo=error))
    (root/'contrastes.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(report['reloj'])
    for k,v in sorted(cells.items()):
        print(k,v['lecturas'],v['puntuales'],v['aciertos'],v['fp'],v['fp_puntuales'])


if __name__=='__main__':
    summarize(Path(sys.argv[1]))
