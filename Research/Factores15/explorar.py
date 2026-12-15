"""Preparar el laboratorio sin red, con vídeo local y resultados ya calculados."""
import csv
import json
from pathlib import Path
import shutil
import sys

from collections import defaultdict

ROOT=Path(__file__).resolve().parent


def number(s):
    return round(float(s),5) if s else None


def dataset(root):
    groups=defaultdict(lambda:defaultdict(list))
    for filename in ('casos','contrastes'):
        with (root/(filename+'.csv')).open() as stream:
            for r in csv.DictReader(stream):
                g=r['lote']
                group={'prueba':'general','replica':'general','largas':'lentas','largas2':'lentas'}.get(g,g)
                seed=r['semilla']
                info={k:r[k] for k in ('id','variante','tipo','curva','escena','operador','causa','brillo','luz','calidad')}
                for key in ['referencia','t90','retirada','inferior','superior','segundos','retencion','ruido','inicio','cruce','error']:
                    info[key]=number(r[key])
                info['fps']=int(r['fps'])
                info['fallo']=r['fuera']=='True' or (r['tipo']=='control' and r['lectura']=='True')
                info['video']=g+'/'+r['id']+'.mp4'
                groups[group][seed].append(info)
    for name,byseed in groups.items():
        for seed,items in byseed.items():
            def order(r):
                if name=='repeticion':return r['retencion']
                if name=='luces':
                    return (0 if r['tipo']=='completo' else 1 if r['operador']!='ausente' else 2,
                            ['ninguno','fijo','movil'].index(r['brillo']))
                return (r['variante'] not in ('base','crf8_ruido0_ninguno'),
                        r['variante'] not in ('compresion','crf22_ruido0_ninguno'),r['variante'])
            items.sort(key=order)
    return {name:sorted(rows.values(),key=lambda items:(not any(r['fallo'] for r in items),
                min((r['referencia'] or 99) for r in items))) for name,rows in groups.items()}


def build(root,dest):
    dest.mkdir(parents=True,exist_ok=True)
    data=dataset(root)
    paths=[r['video'] for group in data.values() for scene in group for r in scene]
    if len(paths)!=len(set(paths)):raise ValueError('Vídeo repetido')
    for name in sorted({p.split('/')[0] for p in paths}):
        out=dest/'Videos'/name
        if not out.exists():shutil.copytree(root/'build'/name,out)
    if any(not (dest/'Videos'/p).is_file() for p in paths):raise ValueError('Falta vídeo')
    doc=(ROOT/'laboratorio.html').read_text()
    payload=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    (dest/'Simulador.html').write_text(doc.replace('/*CASOS*/{}',payload))
    for name in ['casos.csv','contrastes.csv','resumen.json','contrastes.json']:
        shutil.copyfile(root/name,dest/name)
    print(len(paths),'vídeos en',dest)


if __name__=='__main__':
    build(Path(sys.argv[1]),Path(sys.argv[2]))
