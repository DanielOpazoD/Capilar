"""Reproducir los cambios y las abstenciones de desarrollo con el binario de entrega."""
import json
import math
import os
from pathlib import Path
import subprocess
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from Research.Optica11.escenas import design,render
from Research.Optica11.recompresion import recode
from Research.Cruce12.evaluar import detail,verify,require,change

# Movimiento esperado de la presentación. +1 añade la cifra y −1 deja la banda.
CASES=[('prueba',63,0,1),('prueba',417,0,1),('prueba',842,0,-1),
       ('prueba',1162,0,-1),('prueba',842,18,-1),('prueba',1108,18,0),
       ('replica',179,0,0),('replica',941,0,0),('prueba',887,0,0)]


def main():
    root=Path(sys.argv[1]).resolve()
    os.chdir(root)
    for folder in ['prueba','prueba-crf18','replica','regresion']:
        Path('build',folder).mkdir(exist_ok=True,parents=True)
    videos,labels=[],{}
    for name,i,crf,expected in CASES:
        lab=render(design(name)[i])
        src=Path(recode((name,lab['id'],crf))) if crf else Path('build',name,lab['id']+'.mp4')
        code=name[0]+str(crf)+'-'+lab['id']
        dest=Path('build/regresion',code+'.mp4')
        dest.write_bytes(src.read_bytes())
        labels[code]=dict(lab,id=code)
        videos.append(dest)
    results=[]
    for v in ['ref','primero','interfaz','entrega']:
        binary=root/'src'/v/'build/Pulp.app/Contents/MacOS/Pulp'
        raw=subprocess.check_output([binary,*videos],env=dict(os.environ,CAPILAR_AUDIT='1'),text=True)
        data=list(map(json.loads,raw.splitlines()))
        require([x['id'] for x in data]==list(labels),'Orden')
        results.append(data)
    require(results[1]==results[2],'Cambió el motor entre prueba y entrega')
    cases=[]
    final=[]
    for (name,i,crf,expected),a,b,c in zip(CASES,*results[:2],results[3]):
        lab=labels[a['id']]
        start=math.ceil(lab['fps']*lab['release'])/lab['fps']
        ref=float(lab['t90'])-(start-lab['release']) if lab['t90'] else None
        row=(lab,ref,start,a,b)
        verify(row)
        require(change(row)==expected and 'seconds' in b,'Presentación inesperada '+lab['id'])
        cases.append(detail(row))
        delivered=(*row[:4],c)
        verify(delivered)
        require(change(delivered)==max(0,expected),'Cifra de entrega '+lab['id'])
        if expected<0:
            require(c['localStatus']=='discrepancia_extrema','Falta el aviso')
        final.append(dict(detail(delivered),revision=c.get('localStatus')))
    Path('resultados').mkdir(exist_ok=True)
    Path('resultados/regresion.json').write_text(json.dumps(cases,sort_keys=True,indent=2,
        ensure_ascii=False,allow_nan=False)+'\n')
    Path('resultados/regresion-entrega.json').write_text(json.dumps(final,sort_keys=True,indent=2,
        ensure_ascii=False,allow_nan=False)+'\n')
    print('Nueve casos en cuatro binarios. Las discrepancias quedan como aviso.')


if __name__=='__main__':
    main()
